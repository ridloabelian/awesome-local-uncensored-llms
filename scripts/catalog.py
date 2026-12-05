#!/usr/bin/env python3
"""Sync, render, validate, and query the awesome-local-uncensored-llms catalog."""

from __future__ import annotations

import argparse
import concurrent.futures
import csv
import datetime as dt
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_JSON_PATH = ROOT_DIR / "data" / "models.json"
DEFAULT_CSV_PATH = ROOT_DIR / "data" / "models.csv"
DEFAULT_README_PATH = ROOT_DIR / "README.md"
DEFAULT_AUDIT_PATH = ROOT_DIR / "CATALOG_AUDIT.md"

QUANT_BPP: dict[str, float] = {
    "Q4_K_M": 0.55,
    "Q8_0": 1.05,
    "FP16": 2.00,
}
OVERHEAD = 1.15

BACKEND_RATIO: dict[str, float] = {
    "gpu_vram": 1.0,
    "apple_silicon": 2.0 / 3.0,
    "cpu_ram": 0.5,
}

TIER_ORDER = ["<=8GB", "12-16GB", "24GB", "32-48GB", "64GB+"]
TIER_META: dict[str, tuple[str, str, str]] = {
    "<=8GB": ("≤ 8 GB VRAM", "≤ 8.0 GB", "Entry GPUs (RTX 3060 8GB, 4060, 8GB Apple Silicon)"),
    "12-16GB": ("12–16 GB VRAM (Sweet-Spot)", "8.1 – 16.0 GB", "Mainstream GPUs (RTX 3060 12GB, 4060 Ti 16GB, 4080, 5070 Ti)"),
    "24GB": ("24 GB VRAM", "16.1 – 24.0 GB", "Prosumer GPUs (RTX 3090, 4090, 7900 XTX, 32GB Unified)"),
    "32-48GB": ("32–48 GB VRAM", "24.1 – 48.0 GB", "Workstation / Enthusiast (RTX 5090 32GB, A6000 48GB, 64GB Unified)"),
    "64GB+": ("64 GB+ Unified RAM / Multi-GPU", "> 48.0 GB", "Server / Multi-GPU / Mac Studio Ultra (96GB–512GB+ RAM)"),
}

Q4_PRIORITY = ["Q4_K_M", "Q4_K_P", "UD-Q4_K_XL", "AD-Q4_K", "Q4_K_S", "IQ4_XS"]
Q8_PRIORITY = ["Q8_0", "Q8_K_P"]

AUX_GGUF_RE = re.compile(r"(^|/)(mtp|imatrix|dspark)|mmproj|lora|fastmtp", re.IGNORECASE)
SHARD_SUFFIX_RE = re.compile(r"-\d{5}-of-\d{5}$")
QUANT_TOKEN_RE = re.compile(
    r"(?:^|[-._])("
    r"(?:UD|AD|QAD)-(?:IQ\d+(?:_[A-Za-z0-9]+)*|Q\d+(?:_[A-Za-z0-9]+)*)"
    r"|Mix-\d+[GM]"
    r"|IQ\d+(?:_[A-Za-z0-9]+)*"
    r"|Q\d+(?:_[A-Za-z0-9]+)*"
    r"|BF16|FP16|F16|F32"
    r")$",
    re.IGNORECASE,
)

DTYPE_BYTES = {
    "F64": 8,
    "I64": 8,
    "U64": 8,
    "F32": 4,
    "I32": 4,
    "U32": 4,
    "BF16": 2,
    "F16": 2,
    "I16": 2,
    "U16": 2,
    "F8_E4M3": 1,
    "F8_E5M2": 1,
    "I8": 1,
    "U8": 1,
}

CSV_COLUMNS = [
    "rank",
    "id",
    "source_group",
    "curated_source",
    "status",
    "http_status",
    "params_b",
    "params_source",
    "active_params_label",
    "architecture",
    "format",
    "license",
    "gated",
    "context_length",
    "downloads",
    "likes",
    "last_modified",
    "actual_q4_quant",
    "actual_q4_gb",
    "actual_q8_quant",
    "actual_q8_gb",
    "smallest_gguf_quant",
    "smallest_gguf_gb",
    "native_weights_gb",
    "est_q4_gb",
    "est_q8_gb",
    "est_fp16_gb",
    "vram_tier",
    "audited_at",
    "notes",
]


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def estimate_vram_gb(params_b: float, quant: str) -> float:
    """Estimate weights-only VRAM/RAM footprint using `params_b * bpw * 1.15`."""
    if quant not in QUANT_BPP:
        raise ValueError(f"Unsupported quant: {quant}")
    return round(float(params_b) * QUANT_BPP[quant] * OVERHEAD, 1)


def classify_vram_tier(est_q4_gb: float) -> str:
    """Bucket a model into a hardware VRAM tier based on its estimated Q4_K_M footprint."""
    val = float(est_q4_gb)
    if val <= 8.0:
        return "<=8GB"
    if val <= 16.0:
        return "12-16GB"
    if val <= 24.0:
        return "24GB"
    if val <= 48.0:
        return "32-48GB"
    return "64GB+"


def _blob_size_bytes(sibling: dict[str, Any]) -> int:
    """Extract byte size from an HF Hub sibling record."""
    size = sibling.get("size")
    if size is None:
        lfs = sibling.get("lfs")
        if isinstance(lfs, dict):
            size = lfs.get("size")
    return int(size or 0)


def is_auxiliary_gguf(rfilename: str) -> bool:
    """Return True if a GGUF file is an auxiliary artifact or non-primary branch."""
    lower = rfilename.lower()
    if lower.startswith(("experimental/", "research/")):
        return True
    return bool(AUX_GGUF_RE.search(rfilename))


def _normalize_quant_token(token: str) -> str:
    """Normalize casing on quantization identifiers while preserving Mix-128G formatting."""
    if token.lower().startswith("mix-"):
        return f"Mix-{token[4:].upper()}"
    return token.upper()


def extract_gguf_quant(rfilename: str) -> str | None:
    """Extract a normalized quantization label from a GGUF relative path."""
    if not rfilename.lower().endswith(".gguf") or is_auxiliary_gguf(rfilename):
        return None
    base = rfilename.rsplit("/", 1)[-1][:-5]
    stem = SHARD_SUFFIX_RE.sub("", base)
    match = QUANT_TOKEN_RE.search(stem)
    if match:
        return _normalize_quant_token(match.group(1))
    if "/" in rfilename:
        top_dir = rfilename.split("/", 1)[0]
        dir_match = QUANT_TOKEN_RE.search(top_dir)
        if dir_match:
            return _normalize_quant_token(dir_match.group(1))
    return "GGUF"


def parse_gguf_quants(siblings: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate GGUF shard byte sizes per quant and pick representative Q4/Q8/smallest sizes."""
    grouped: dict[str, dict[str, int]] = {}
    for sib in siblings:
        rfilename = sib.get("rfilename") or ""
        quant = extract_gguf_quant(rfilename)
        if not quant:
            continue
        bucket = grouped.setdefault(quant, {"bytes": 0, "shards": 0})
        bucket["bytes"] += _blob_size_bytes(sib)
        bucket["shards"] += 1

    available_quants = [
        {
            "quant": quant,
            "gb": round(info["bytes"] / 1e9, 2),
            "shards": info["shards"],
        }
        for quant, info in sorted(grouped.items(), key=lambda item: (item[1]["bytes"], item[0]))
    ]
    by_quant = {item["quant"].upper(): item for item in available_quants}

    actual_q4_quant: str | None = None
    actual_q4_gb: float | None = None
    for candidate in Q4_PRIORITY:
        hit = by_quant.get(candidate.upper())
        if hit and hit["gb"] > 0:
            actual_q4_quant = hit["quant"]
            actual_q4_gb = hit["gb"]
            break

    actual_q8_quant: str | None = None
    actual_q8_gb: float | None = None
    for candidate in Q8_PRIORITY:
        hit = by_quant.get(candidate.upper())
        if hit and hit["gb"] > 0:
            actual_q8_quant = hit["quant"]
            actual_q8_gb = hit["gb"]
            break

    nonzero = [item for item in available_quants if item["gb"] > 0]
    smallest = min(nonzero, key=lambda item: item["gb"]) if nonzero else None

    return {
        "available_quants": available_quants,
        "actual_q4_quant": actual_q4_quant,
        "actual_q4_gb": actual_q4_gb,
        "actual_q8_quant": actual_q8_quant,
        "actual_q8_gb": actual_q8_gb,
        "smallest_gguf_quant": smallest["quant"] if smallest else None,
        "smallest_gguf_gb": smallest["gb"] if smallest else None,
    }


def compute_native_weights_gb(
    siblings: list[dict[str, Any]],
    safetensors_meta: dict[str, Any] | None = None,
) -> float | None:
    """Compute primary Safetensors or PyTorch .bin weight size in GB without double-counting checkpoints."""
    st_files = [s for s in siblings if (s.get("rfilename") or "").lower().endswith(".safetensors")]
    if st_files:
        root_st = [s for s in st_files if "/" not in (s.get("rfilename") or "")]
        if root_st:
            total_bytes = sum(_blob_size_bytes(s) for s in root_st)
        else:
            groups: dict[str, list[dict[str, Any]]] = {}
            for sib in st_files:
                top_dir = (sib.get("rfilename") or "").split("/", 1)[0]
                groups.setdefault(top_dir, []).append(sib)
            chosen_dir = sorted(groups.keys())[-1]
            total_bytes = sum(_blob_size_bytes(s) for s in groups[chosen_dir])
        if total_bytes > 0:
            return round(total_bytes / 1e9, 2)

        params_map = (safetensors_meta or {}).get("parameters") or {}
        if isinstance(params_map, dict) and params_map:
            est_bytes = sum(int(count) * DTYPE_BYTES.get(dtype, 2) for dtype, count in params_map.items())
            if est_bytes > 0:
                return round(est_bytes / 1e9, 2)

    bin_files = [
        s
        for s in siblings
        if (s.get("rfilename") or "").lower().endswith(".bin")
        and not any(
            skip in (s.get("rfilename") or "").lower()
            for skip in ("training_args", "optimizer", "scheduler", "rng_state")
        )
    ]
    if bin_files:
        root_bins = [s for s in bin_files if "/" not in (s.get("rfilename") or "")]
        chosen_bins = root_bins or bin_files
        total_bytes = sum(_blob_size_bytes(s) for s in chosen_bins)
        if total_bytes > 0:
            return round(total_bytes / 1e9, 2)

    return None


def detect_format(
    repo_id: str,
    siblings: list[dict[str, Any]],
    safetensors_meta: dict[str, Any] | None,
    tags: list[str],
) -> str:
    """Detect primary distribution format for a model repository."""
    rid_lower = repo_id.lower()
    tags_lower = {t.lower() for t in tags}

    has_primary_gguf = any(not is_auxiliary_gguf(s.get("rfilename") or "") for s in siblings if (s.get("rfilename") or "").lower().endswith(".gguf"))
    if has_primary_gguf:
        return "GGUF"

    if "jang" in rid_lower or "mlx" in rid_lower or "mlx" in tags_lower:
        return "JANG/MLX"

    st_params = (safetensors_meta or {}).get("parameters") or {}
    if "fp8" in rid_lower or "F8_E4M3" in st_params:
        return "FP8"

    if any((s.get("rfilename") or "").lower().endswith(".safetensors") for s in siblings):
        return "Safetensors"

    if any((s.get("rfilename") or "").lower().endswith(".bin") for s in siblings):
        return "PyTorch (.bin)"

    return "Unknown"


def fetch_hf_model(repo_id: str, timeout: int = 20, max_retries: int = 3) -> tuple[int, dict[str, Any] | None, str | None]:
    """Fetch Hugging Face model API metadata with retries for transient 429/5xx errors."""
    encoded_id = "/".join(urllib.parse.quote(part, safe="") for part in repo_id.split("/"))
    url = f"https://huggingface.co/api/models/{encoded_id}?blobs=true"
    headers = {"User-Agent": "awesome-local-uncensored-llms-catalog/1.0"}
    token = os.environ.get("HF_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    for attempt in range(max_retries):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
                return int(resp.status), payload, None
        except urllib.error.HTTPError as err:
            if err.code in (429, 500, 502, 503, 504) and attempt < max_retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            return int(err.code), None, f"HTTP {err.code}"
        except Exception as exc:  # noqa: BLE001
            if attempt < max_retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            return 0, None, str(exc)
    return 0, None, "Unreachable"


def _extract_license(payload: dict[str, Any]) -> str:
    """Resolve license metadata from HF cardData or tags."""
    card = payload.get("cardData") or {}
    lic = card.get("license")
    if isinstance(lic, list) and lic:
        lic = lic[0]
    if isinstance(lic, str) and lic.strip():
        return lic.strip()
    for tag in payload.get("tags") or []:
        if isinstance(tag, str) and tag.startswith("license:"):
            return tag.split(":", 1)[1].strip() or "other"
    return "other"


def _extract_architecture(payload: dict[str, Any]) -> str | None:
    """Extract architecture name from config or gguf metadata."""
    cfg = payload.get("config") or {}
    arches = cfg.get("architectures")
    if isinstance(arches, list) and arches:
        return str(arches[0])
    if cfg.get("model_type"):
        return str(cfg["model_type"])
    gguf = payload.get("gguf") or {}
    if gguf.get("architecture"):
        return str(gguf["architecture"])
    return None


def _extract_context_length(payload: dict[str, Any]) -> int | None:
    """Extract max context length from gguf or config metadata."""
    gguf = payload.get("gguf") or {}
    if isinstance(gguf.get("context_length"), int):
        return int(gguf["context_length"])
    cfg = payload.get("config") or {}
    for container in (cfg.get("text_config"), cfg):
        if isinstance(container, dict):
            for key in ("max_position_embeddings", "max_seq_len", "seq_length"):
                val = container.get(key)
                if isinstance(val, int) and val > 0:
                    return val
    return None


def enrich_model_entry(entry: dict[str, Any], payload: dict[str, Any] | None, http_status: int, error: str | None, audited_at: str) -> dict[str, Any]:
    """Merge live HF Hub API metadata into a catalog model dictionary."""
    updated = dict(entry)
    updated["http_status"] = http_status
    updated["audited_at"] = audited_at

    if payload is None:
        updated["status"] = "error"
        updated["error"] = error or f"HTTP {http_status}"
        return updated

    updated.pop("error", None)
    updated["status"] = "ok"

    siblings = payload.get("siblings") or []
    st_meta = payload.get("safetensors") or None
    gguf_meta = payload.get("gguf") or None
    tags = payload.get("tags") or []

    override = updated.get("params_b_override")
    if override is not None:
        params_b = round(float(override), 2)
        params_source = "override"
    elif isinstance(st_meta, dict) and st_meta.get("total"):
        params_b = round(float(st_meta["total"]) / 1e9, 2)
        params_source = "hf_safetensors"
    elif isinstance(gguf_meta, dict) and gguf_meta.get("total"):
        params_b = round(float(gguf_meta["total"]) / 1e9, 2)
        params_source = "hf_gguf"
    else:
        params_b = None
        params_source = "missing"

    updated["params_b"] = params_b
    updated["params_source"] = params_source
    updated["architecture"] = _extract_architecture(payload)
    updated["format"] = detect_format(updated["id"], siblings, st_meta, tags)
    updated["license"] = _extract_license(payload)

    gated_val = payload.get("gated")
    updated["gated"] = gated_val if gated_val in ("auto", "manual") else bool(gated_val)
    updated["context_length"] = _extract_context_length(payload)
    updated["downloads"] = int(payload.get("downloads") or 0)
    updated["likes"] = int(payload.get("likes") or 0)
    last_mod = payload.get("lastModified") or ""
    updated["last_modified"] = str(last_mod)[:10] if last_mod else None

    gguf_info = parse_gguf_quants(siblings)
    updated["actual_q4_quant"] = gguf_info["actual_q4_quant"]
    updated["actual_q4_gb"] = gguf_info["actual_q4_gb"]
    updated["actual_q8_quant"] = gguf_info["actual_q8_quant"]
    updated["actual_q8_gb"] = gguf_info["actual_q8_gb"]
    updated["smallest_gguf_quant"] = gguf_info["smallest_gguf_quant"]
    updated["smallest_gguf_gb"] = gguf_info["smallest_gguf_gb"]
    updated["available_quants"] = gguf_info["available_quants"]
    updated["native_weights_gb"] = compute_native_weights_gb(siblings, st_meta)

    if params_b and params_b > 0:
        est_q4 = estimate_vram_gb(params_b, "Q4_K_M")
        updated["est_q4_gb"] = est_q4
        updated["est_q8_gb"] = estimate_vram_gb(params_b, "Q8_0")
        updated["est_fp16_gb"] = estimate_vram_gb(params_b, "FP16")
        updated["vram_tier"] = classify_vram_tier(est_q4)
    else:
        updated["est_q4_gb"] = None
        updated["est_q8_gb"] = None
        updated["est_fp16_gb"] = None
        updated["vram_tier"] = None

    return updated


def load_json(path: Path = DEFAULT_JSON_PATH) -> dict[str, Any]:
    """Load catalog JSON data from disk."""
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def save_json(data: dict[str, Any], path: Path = DEFAULT_JSON_PATH) -> None:
    """Write catalog JSON data deterministically to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def _format_params_cell(model: dict[str, Any]) -> str:
    """Format parameter count with optional MoE/effective label."""
    params_b = model.get("params_b")
    if params_b is None:
        return "—"
    val = float(params_b)
    num_str = f"{val:.1f}B" if val >= 10 else f"{val:.2f}".rstrip("0").rstrip(".") + "B"
    active = model.get("active_params_label")
    return f"{num_str} ({active})" if active else num_str


def _format_model_link(model: dict[str, Any]) -> str:
    """Render clickable Hugging Face markdown link with gated lock badge when gated."""
    rid = model["id"]
    lock = " 🔒" if model.get("gated") else ""
    return f"[`{rid}`](https://huggingface.co/{rid}){lock}"


def _format_actual_artifact(model: dict[str, Any]) -> str:
    """Summarize real downloadable artifact sizes on Hugging Face."""
    fmt = model.get("format") or ""
    q4_gb = model.get("actual_q4_gb")
    q4_q = model.get("actual_q4_quant")
    q8_gb = model.get("actual_q8_gb")
    q8_q = model.get("actual_q8_quant")
    small_gb = model.get("smallest_gguf_gb")
    small_q = model.get("smallest_gguf_quant")
    native_gb = model.get("native_weights_gb")

    if fmt == "GGUF":
        parts: list[str] = []
        if q4_gb is not None:
            parts.append(f"{q4_gb:.1f} GB ({q4_q})")
        if q8_gb is not None:
            parts.append(f"{q8_gb:.1f} GB ({q8_q})")
        if not parts and small_gb is not None:
            parts.append(f"{small_gb:.1f} GB ({small_q} min)")
        return " · ".join(parts) if parts else "GGUF"
    if native_gb is not None:
        label = ".bin" if fmt == "PyTorch (.bin)" else fmt
        return f"{native_gb:.1f} GB ({label})"
    return fmt or "—"


def _format_int(val: Any) -> str:
    """Format integer counts cleanly with thousands separators."""
    if val is None:
        return "—"
    return f"{int(val):,}"


def _replace_marker_block(text: str, marker_name: str, replacement_body: str) -> str:
    """Replace content between `<!-- BEGIN:NAME -->` and `<!-- END:NAME -->` markers."""
    begin = f"<!-- BEGIN:{marker_name} -->"
    end = f"<!-- END:{marker_name} -->"
    pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(text):
        raise ValueError(f"Missing marker pair {begin} ... {end}")
    new_block = f"{begin}\n{replacement_body.strip()}\n{end}"
    return pattern.sub(lambda _: new_block, text, count=1)


def render_csv(data: dict[str, Any]) -> str:
    """Serialize the model catalog into deterministic CSV."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for model in data.get("models", []):
        row = {col: model.get(col, "") for col in CSV_COLUMNS}
        for k, v in list(row.items()):
            if v is None:
                row[k] = ""
        writer.writerow(row)
    return buf.getvalue()


def render_readme(data: dict[str, Any], template_text: str) -> str:
    """Render dynamic README.md sections from catalog JSON."""
    models = data.get("models", [])
    ok_count = sum(1 for m in models if m.get("status") == "ok")
    total_count = len(models)
    audit_date = (data.get("last_synced_at") or "pending")[:10]

    # 1. Badges
    badge_date = audit_date.replace("-", "--")
    badges_lines = [
        f"[![CC0-1.0 License](https://img.shields.io/badge/License-CC0_1.0-lightgrey.svg)](LICENSE)",
        f"[![Verified Models](https://img.shields.io/badge/Verified_Models-{ok_count}%2F{total_count}-brightgreen.svg)](CATALOG_AUDIT.md)",
        f"[![Last Audited](https://img.shields.io/badge/Last_Audited-{badge_date}-blue.svg)](CATALOG_AUDIT.md)",
        f"[![Catalog Audit CI](https://github.com/ridloabelian/awesome-local-uncensored-llms/actions/workflows/catalog-audit.yml/badge.svg)](https://github.com/ridloabelian/awesome-local-uncensored-llms/actions/workflows/catalog-audit.yml)",
    ]
    out = _replace_marker_block(template_text, "BADGES", " ".join(badges_lines))

    # 2. Summary by tier
    format_counts: dict[str, int] = {}
    for m in models:
        fmt = m.get("format") or "Unknown"
        format_counts[fmt] = format_counts.get(fmt, 0) + 1
    fmt_summary = ", ".join(f"**{cnt}** {fmt}" for fmt, cnt in sorted(format_counts.items(), key=lambda x: (-x[1], x[0])))
    gated_cnt = sum(1 for m in models if m.get("gated"))

    summary_lines = [
        f"**Catalog Snapshot ({audit_date}):** **{ok_count}/{total_count}** live verified repositories · Formats: {fmt_summary} · Gated (free request): **{gated_cnt}** (`🔒`).",
        "",
        "| Hardware Tier | Est. `Q4_K_M` Range | Models | Typical Hardware |",
        "|---|---|---:|---|",
    ]
    for tier in TIER_ORDER:
        title, q_range, hw_desc = TIER_META[tier]
        cnt = sum(1 for m in models if m.get("vram_tier") == tier)
        summary_lines.append(f"| {title} | {q_range} | {cnt} | {hw_desc} |")
    out = _replace_marker_block(out, "SUMMARY", "\n".join(summary_lines))

    # 3. Tiered tables
    tier_blocks: list[str] = []
    for tier in TIER_ORDER:
        title, q_range, hw_desc = TIER_META[tier]
        tier_models = sorted(
            [m for m in models if m.get("vram_tier") == tier],
            key=lambda m: (float(m.get("params_b") or 9999), int(m.get("rank") or 9999)),
        )
        tier_blocks.append(f"### {title}")
        tier_blocks.append("")
        tier_blocks.append(f"*{hw_desc} — Estimated `Q4_K_M` weights: {q_range} ({len(tier_models)} models).*")
        tier_blocks.append("")
        tier_blocks.append("| # | Model | Params | Format | Actual Q4 / Native | Est. Q4_K_M | License | Notes |")
        tier_blocks.append("|---:|---|---|---|---:|---:|---|---|")
        for m in tier_models:
            if m.get("actual_q4_gb") is not None:
                actual_col = f"{m['actual_q4_gb']:.1f} GB ({m['actual_q4_quant']})"
            elif m.get("smallest_gguf_gb") is not None:
                actual_col = f"{m['smallest_gguf_gb']:.1f} GB ({m['smallest_gguf_quant']} min)"
            elif m.get("native_weights_gb") is not None:
                fmt_label = ".bin" if m.get("format") == "PyTorch (.bin)" else m.get("format")
                actual_col = f"{m['native_weights_gb']:.1f} GB ({fmt_label})"
            else:
                actual_col = "—"
            note = m.get("notes") or (f"Curated: {m.get('curated_source')}" if m.get("source_group") == "addition" else "—")
            tier_blocks.append(
                f"| {m['rank']} | {_format_model_link(m)} | {_format_params_cell(m)} | {m.get('format') or '—'} | "
                f"{actual_col} | ~{m['est_q4_gb']:.1f} GB | `{m.get('license') or 'other'}` | {note} |"
            )
        tier_blocks.append("")
    out = _replace_marker_block(out, "TIERS", "\n".join(tier_blocks))

    # 4. Complete indexed catalog
    full_lines = [
        "| # | Model | Params | Format | Actual Artifact | Est. Q4_K_M | Est. Q8_0 | Est. FP16 | License |",
        "|---:|---|---|---|---:|---:|---:|---:|---|",
    ]
    for m in sorted(models, key=lambda x: int(x.get("rank") or 9999)):
        est_q4 = f"~{m['est_q4_gb']:.1f} GB" if m.get("est_q4_gb") is not None else "—"
        est_q8 = f"~{m['est_q8_gb']:.1f} GB" if m.get("est_q8_gb") is not None else "—"
        est_fp16 = f"~{m['est_fp16_gb']:.1f} GB" if m.get("est_fp16_gb") is not None else "—"
        full_lines.append(
            f"| {m['rank']} | {_format_model_link(m)} | {_format_params_cell(m)} | {m.get('format') or '—'} | "
            f"{_format_actual_artifact(m)} | {est_q4} | {est_q8} | {est_fp16} | `{m.get('license') or 'other'}` |"
        )
    out = _replace_marker_block(out, "FULL_CATALOG", "\n".join(full_lines))
    return out


def render_catalog_audit(data: dict[str, Any], template_text: str) -> str:
    """Render live Hugging Face API audit stats and full verification table in CATALOG_AUDIT.md."""
    models = data.get("models", [])
    audit_date = (data.get("last_synced_at") or "pending")[:10]
    ok_cnt = sum(1 for m in models if m.get("status") == "ok")
    err_cnt = len(models) - ok_cnt
    gated_cnt = sum(1 for m in models if m.get("gated"))
    total_dl = sum(int(m.get("downloads") or 0) for m in models)
    total_likes = sum(int(m.get("likes") or 0) for m in models)

    stats_lines = [
        "| Metric | Value |",
        "|---|---|",
        f"| Audit Timestamp (UTC) | `{data.get('last_synced_at') or 'pending'}` (date: `{audit_date}`) |",
        f"| Total Curated Repositories | {len(models)} |",
        f"| Accessible (`HTTP 200`) | {ok_cnt} |",
        f"| Errors / Unreachable | {err_cnt} |",
        f"| Gated (`auto` / `manual`) | {gated_cnt} |",
        f"| Combined HF Downloads (30d) | {total_dl:,} |",
        f"| Combined HF Likes | {total_likes:,} |",
    ]
    out = _replace_marker_block(template_text, "AUDIT_STATS", "\n".join(stats_lines))

    table_lines = [
        "| # | Repository | Status | Format | Params | Est. Q4_K_M | Native / GGUF | Gated | License | Downloads | Likes | Last Modified |",
        "|---:|---|---|---|---:|---:|---:|---|---|---:|---:|---|",
    ]
    for m in sorted(models, key=lambda x: int(x.get("rank") or 9999)):
        status_str = "OK" if m.get("status") == "ok" else f"ERR ({m.get('http_status')})"
        gated_str = str(m.get("gated")) if m.get("gated") else "false"
        est_q4 = f"~{m['est_q4_gb']:.1f} GB" if m.get("est_q4_gb") is not None else "—"
        table_lines.append(
            f"| {m['rank']} | [`{m['id']}`](https://huggingface.co/{m['id']}) | {status_str} | "
            f"{m.get('format') or '—'} | {_format_params_cell(m)} | {est_q4} | {_format_actual_artifact(m)} | "
            f"`{gated_str}` | `{m.get('license') or 'other'}` | {_format_int(m.get('downloads'))} | "
            f"{_format_int(m.get('likes'))} | {m.get('last_modified') or '—'} |"
        )
    out = _replace_marker_block(out, "AUDIT_TABLE", "\n".join(table_lines))
    return out


def validate_catalog(data: dict[str, Any], readme_text: str, audit_text: str, csv_text: str) -> list[str]:
    """Run offline integrity checks across data/models.json and rendered artifacts."""
    errors: list[str] = []

    if data.get("schema_version") != 1:
        errors.append(f"Unexpected schema_version: {data.get('schema_version')!r}")

    models = data.get("models")
    if not isinstance(models, list) or len(models) != 54:
        errors.append(f"Expected 54 unique models in data/models.json, found {len(models) if isinstance(models, list) else type(models).__name__}")
        return errors

    seen_ids: set[str] = set()
    seen_ranks: set[int] = set()
    for idx, m in enumerate(models, 1):
        rid = m.get("id")
        if not rid or not isinstance(rid, str):
            errors.append(f"Model index {idx} missing valid id")
            continue
        if rid in seen_ids:
            errors.append(f"Duplicate model id: {rid}")
        seen_ids.add(rid)

        rank = m.get("rank")
        if not isinstance(rank, int) or rank in seen_ranks:
            errors.append(f"Invalid or duplicate rank for {rid}: {rank!r}")
        else:
            seen_ranks.add(rank)

        if m.get("status") != "ok":
            errors.append(f"Model {rid} status is {m.get('status')!r} (expected 'ok')")

        params_b = m.get("params_b")
        if not isinstance(params_b, (int, float)) or params_b <= 0:
            errors.append(f"Model {rid} has invalid params_b: {params_b!r}")
            continue

        for q, field in (("Q4_K_M", "est_q4_gb"), ("Q8_0", "est_q8_gb"), ("FP16", "est_fp16_gb")):
            expected_val = estimate_vram_gb(float(params_b), q)
            if m.get(field) != expected_val:
                errors.append(f"Model {rid} {field}={m.get(field)!r} != expected {expected_val!r}")

        expected_tier = classify_vram_tier(estimate_vram_gb(float(params_b), "Q4_K_M"))
        if m.get("vram_tier") != expected_tier:
            errors.append(f"Model {rid} vram_tier={m.get('vram_tier')!r} != expected {expected_tier!r}")

    if "Check repo" in readme_text:
        errors.append("README.md still contains 'Check repo' placeholders")

    try:
        expected_readme = render_readme(data, readme_text)
        if expected_readme != readme_text:
            errors.append("README.md is out of sync with data/models.json (run `python3 scripts/catalog.py render`)")
    except ValueError as exc:
        errors.append(f"README.md marker error: {exc}")

    try:
        expected_audit = render_catalog_audit(data, audit_text)
        if expected_audit != audit_text:
            errors.append("CATALOG_AUDIT.md is out of sync with data/models.json (run `python3 scripts/catalog.py render`)")
    except ValueError as exc:
        errors.append(f"CATALOG_AUDIT.md marker error: {exc}")

    expected_csv = render_csv(data)
    if expected_csv != csv_text:
        errors.append("data/models.csv is out of sync with data/models.json (run `python3 scripts/catalog.py render`)")

    return errors


def _effective_footprint_gb(model: dict[str, Any], quant: str) -> tuple[float | None, str]:
    """Return estimated total runtime footprint (GB) and its source for a requested quant."""
    if quant == "Q4_K_M" and model.get("actual_q4_gb") is not None:
        return round(float(model["actual_q4_gb"]) * 1.1, 2), f"actual:{model['actual_q4_quant']}"
    if quant == "Q8_0" and model.get("actual_q8_gb") is not None:
        return round(float(model["actual_q8_gb"]) * 1.1, 2), f"actual:{model['actual_q8_quant']}"
    field_map = {"Q4_K_M": "est_q4_gb", "Q8_0": "est_q8_gb", "FP16": "est_fp16_gb"}
    val = model.get(field_map[quant])
    if val is None:
        return None, "missing"
    return round(float(val), 2), "formula"


def recommend_models(
    models: list[dict[str, Any]],
    vram: float,
    quant: str = "Q4_K_M",
    backend: str = "gpu_vram",
    headroom: float = 1.5,
    ctx_gb: float = 1.5,
    fmt: str | None = None,
    exclude_gated: bool = False,
    sort_by: str = "params",
    limit: int = 15,
) -> dict[str, Any]:
    """Filter and rank catalog models that fit within a user's hardware budget."""
    if vram <= 0:
        raise ValueError("--vram must be positive")
    if quant not in QUANT_BPP:
        raise ValueError(f"Unsupported quant: {quant}")
    if backend not in BACKEND_RATIO:
        raise ValueError(f"Unsupported backend: {backend}")

    usable_pool_gb = round(float(vram) * BACKEND_RATIO[backend], 2)
    model_budget_gb = round(max(0.0, usable_pool_gb - float(headroom) - float(ctx_gb)), 2)

    candidates: list[dict[str, Any]] = []
    for m in models:
        if m.get("status") != "ok":
            continue
        if exclude_gated and m.get("gated"):
            continue
        if fmt and (m.get("format") or "").lower() != fmt.lower():
            continue
        footprint_gb, size_source = _effective_footprint_gb(m, quant)
        if footprint_gb is None or footprint_gb > model_budget_gb:
            continue
        candidates.append(
            {
                "rank": m.get("rank"),
                "id": m["id"],
                "params_b": m.get("params_b"),
                "active_params_label": m.get("active_params_label"),
                "format": m.get("format"),
                "footprint_gb": footprint_gb,
                "size_source": size_source,
                "headroom_left_gb": round(model_budget_gb - footprint_gb, 2),
                "gated": bool(m.get("gated")),
                "license": m.get("license"),
                "downloads": int(m.get("downloads") or 0),
                "likes": int(m.get("likes") or 0),
            }
        )

    if sort_by == "downloads":
        candidates.sort(key=lambda x: (-x["downloads"], -(x["params_b"] or 0)))
    elif sort_by == "likes":
        candidates.sort(key=lambda x: (-x["likes"], -(x["params_b"] or 0)))
    else:
        candidates.sort(key=lambda x: (-(x["params_b"] or 0), -x["downloads"]))

    return {
        "backend": backend,
        "total_mem_gb": round(float(vram), 2),
        "usable_pool_gb": usable_pool_gb,
        "headroom_gb": round(float(headroom), 2),
        "ctx_gb": round(float(ctx_gb), 2),
        "model_budget_gb": model_budget_gb,
        "quant": quant,
        "total_matching": len(candidates),
        "results": candidates[: max(1, int(limit))],
    }


def cmd_sync(args: argparse.Namespace) -> int:
    """Sync live metadata from Hugging Face Hub API into data/models.json."""
    json_path = Path(args.json_path)
    data = load_json(json_path)
    models = data["models"]

    targets = models if not args.only else [m for m in models if m["id"] == args.only]
    if args.only and not targets:
        print(f"Model id not found in {json_path}: {args.only}", file=sys.stderr)
        return 1

    audited_at = utc_now_iso()
    results: dict[str, tuple[int, dict[str, Any] | None, str | None]] = {}

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        future_map = {pool.submit(fetch_hf_model, m["id"]): m["id"] for m in targets}
        for fut in concurrent.futures.as_completed(future_map):
            rid = future_map[fut]
            results[rid] = fut.result()

    errors = 0
    for idx, entry in enumerate(models):
        rid = entry["id"]
        if rid not in results:
            continue
        code, payload, err = results[rid]
        enriched = enrich_model_entry(entry, payload, code, err, audited_at)
        models[idx] = enriched
        if enriched["status"] != "ok":
            errors += 1
            print(f"[ERROR] {rid}: {enriched.get('error')}", file=sys.stderr)
        else:
            print(
                f"[OK] {rid} | {enriched['format']} | {enriched['params_b']}B ({enriched['params_source']}) | "
                f"Q4~{enriched['est_q4_gb']}GB | tier={enriched['vram_tier']}"
            )

    if not args.dry_run:
        data["last_synced_at"] = audited_at
        save_json(data, json_path)
        print(f"\nSaved {len(targets)} synced entries to {json_path}")
    else:
        print(f"\nDry run complete ({len(targets)} checked, {errors} errors)")

    if args.fail_on_error and errors > 0:
        return 1
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    """Render data/models.csv, README.md, and CATALOG_AUDIT.md from data/models.json."""
    data = load_json(Path(args.json_path))

    csv_path = Path(args.csv_path)
    csv_path.write_text(render_csv(data), encoding="utf-8")

    readme_path = Path(args.readme_path)
    readme_text = readme_path.read_text(encoding="utf-8")
    readme_path.write_text(render_readme(data, readme_text), encoding="utf-8")

    audit_path = Path(args.audit_path)
    audit_text = audit_path.read_text(encoding="utf-8")
    audit_path.write_text(render_catalog_audit(data, audit_text), encoding="utf-8")

    print(f"Rendered {csv_path}, {readme_path}, and {audit_path}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    """Verify catalog schema, sizing math, and rendered files without network calls."""
    data = load_json(Path(args.json_path))
    readme_text = Path(args.readme_path).read_text(encoding="utf-8")
    audit_text = Path(args.audit_path).read_text(encoding="utf-8")
    csv_text = Path(args.csv_path).read_text(encoding="utf-8")

    errors = validate_catalog(data, readme_text, audit_text, csv_text)
    if errors:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    print(f"[PASS] All {len(data['models'])} models valid; README.md, CATALOG_AUDIT.md, and data/models.csv are in sync.")
    return 0


def cmd_recommend(args: argparse.Namespace) -> int:
    """Recommend local uncensored LLMs fitting a target memory budget."""
    data = load_json(Path(args.json_path))
    report = recommend_models(
        models=data.get("models", []),
        vram=args.vram,
        quant=args.quant,
        backend=args.backend,
        headroom=args.headroom,
        ctx_gb=args.ctx_gb,
        fmt=args.format,
        exclude_gated=args.exclude_gated,
        sort_by=args.sort,
        limit=args.limit,
    )

    if args.json:
        print(json.dumps(report, indent=2))
        return 0

    print(
        f"Hardware: {report['total_mem_gb']} GB ({report['backend']}) -> "
        f"Usable pool: {report['usable_pool_gb']} GB | Model budget: {report['model_budget_gb']} GB "
        f"(after {report['headroom_gb']} GB headroom + {report['ctx_gb']} GB KV cache)"
    )
    print(f"Quant: {report['quant']} | Matching models: {report['total_matching']} (showing top {len(report['results'])})\n")

    if not report["results"]:
        print("No models fit within this budget. Try a smaller quant (Q4_K_M), lower --ctx-gb, or higher --vram.")
        return 0

    header = f"{'#':>2}  {'Model':<68} {'Params':<14} {'Format':<12} {'Est/Act':>8}  {'Source':<16} {'Margin':>7}  {'DL':>9}"
    print(header)
    print("-" * len(header))
    for item in report["results"]:
        p_str = f"{item['params_b']}B" + (f" ({item['active_params_label']})" if item.get("active_params_label") else "")
        lock = " [gated]" if item["gated"] else ""
        model_label = f"{item['id']}{lock}"
        if len(model_label) > 68:
            model_label = model_label[:65] + "..."
        print(
            f"{item['rank']:>2}  {model_label:<68} {p_str:<14} {item['format']:<12} "
            f"{item['footprint_gb']:>6.1f}GB  {item['size_source']:<16} {item['headroom_left_gb']:>+6.1f}G  {item['downloads']:>9,}"
        )
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser."""
    parser = argparse.ArgumentParser(description="Awesome Local Uncensored LLMs catalog CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_sync = sub.add_parser("sync", help="Fetch live metadata from Hugging Face Hub API")
    p_sync.add_argument("--json-path", default=str(DEFAULT_JSON_PATH))
    p_sync.add_argument("--only", help="Sync only a single owner/repo entry")
    p_sync.add_argument("--dry-run", action="store_true", help="Check API responses without writing data/models.json")
    p_sync.add_argument("--fail-on-error", action="store_true", help="Exit non-zero if any model fails API audit")
    p_sync.set_defaults(func=cmd_sync)

    p_render = sub.add_parser("render", help="Render README.md, CATALOG_AUDIT.md, and data/models.csv")
    p_render.add_argument("--json-path", default=str(DEFAULT_JSON_PATH))
    p_render.add_argument("--csv-path", default=str(DEFAULT_CSV_PATH))
    p_render.add_argument("--readme-path", default=str(DEFAULT_README_PATH))
    p_render.add_argument("--audit-path", default=str(DEFAULT_AUDIT_PATH))
    p_render.set_defaults(func=cmd_render)

    p_check = sub.add_parser("check", help="Validate catalog integrity and rendered consistency offline")
    p_check.add_argument("--json-path", default=str(DEFAULT_JSON_PATH))
    p_check.add_argument("--csv-path", default=str(DEFAULT_CSV_PATH))
    p_check.add_argument("--readme-path", default=str(DEFAULT_README_PATH))
    p_check.add_argument("--audit-path", default=str(DEFAULT_AUDIT_PATH))
    p_check.set_defaults(func=cmd_check)

    p_rec = sub.add_parser("recommend", help="Find models that fit your VRAM/RAM budget")
    p_rec.add_argument("--json-path", default=str(DEFAULT_JSON_PATH))
    p_rec.add_argument("--vram", type=float, required=True, help="Total GPU VRAM or system RAM in GB")
    p_rec.add_argument("--quant", choices=list(QUANT_BPP.keys()), default="Q4_K_M")
    p_rec.add_argument("--backend", choices=list(BACKEND_RATIO.keys()), default="gpu_vram")
    p_rec.add_argument("--headroom", type=float, default=1.5, help="OS/runtime overhead buffer in GB (default: 1.5)")
    p_rec.add_argument("--ctx-gb", type=float, default=1.5, help="KV-cache reservation in GB (default: 1.5)")
    p_rec.add_argument("--format", help="Filter by distribution format (e.g., GGUF, FP8, Safetensors)")
    p_rec.add_argument("--exclude-gated", action="store_true", help="Exclude gated Hugging Face models")
    p_rec.add_argument("--sort", choices=["params", "downloads", "likes"], default="params")
    p_rec.add_argument("--limit", type=int, default=15)
    p_rec.add_argument("--json", action="store_true", help="Output JSON instead of a table")
    p_rec.set_defaults(func=cmd_recommend)

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
