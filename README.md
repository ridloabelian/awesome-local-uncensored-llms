# Awesome Local Uncensored LLMs (with Hardware Sizing)

<!-- BEGIN:BADGES -->
[![CC0-1.0 License](https://img.shields.io/badge/License-CC0_1.0-lightgrey.svg)](LICENSE) [![Verified Models](https://img.shields.io/badge/Verified_Models-54%2F54-brightgreen.svg)](CATALOG_AUDIT.md) [![Last Audited](https://img.shields.io/badge/Last_Audited-2026--12--05-blue.svg)](CATALOG_AUDIT.md) [![Catalog Audit CI](https://github.com/ridloabelian/awesome-local-uncensored-llms/actions/workflows/catalog-audit.yml/badge.svg)](https://github.com/ridloabelian/awesome-local-uncensored-llms/actions/workflows/catalog-audit.yml)
<!-- END:BADGES -->

Curated, live-audited catalog of **54 free uncensored, abliterated, and heretic open-weight LLMs** on Hugging Face, enriched with **live artifact byte sizes** and **estimated local RAM/VRAM requirements** (`Q4_K_M`, `Q8_0`, `FP16`) for sovereign local inference.

> **Curated Sources:** [@sakatayasha](https://x.com/sakatayasha/status/2127748051209277605), [@alannnfx](https://x.com/alannnfx/status/2117851057703575639), [@Akasheth_](https://x.com/Akasheth_/status/2127357889119764597), and the [Hugging Face Collection](https://huggingface.co/collections/ridloabelian/abliterated-and-uncensored-models-alignment-research-6b122c1dafe47f238e955704).
> **Machine-Readable Data:** [`data/models.json`](data/models.json) · [`data/models.csv`](data/models.csv) · [Audit Report](CATALOG_AUDIT.md) · [Contributing](CONTRIBUTING.md)

## Contents

- [Quick Start & Hardware Recommender](#quick-start--hardware-recommender)
- [Sizing Methodology & Legend](#sizing-methodology--legend)
- [Summary by Hardware Tier](#summary-by-hardware-tier)
- [Models by Hardware Tier](#models-by-hardware-tier)
- [Complete Indexed Catalog](#complete-indexed-catalog)
- [Local Inference Runtimes](#local-inference-runtimes)
- [Related](#related)
- [Disclaimer & License](#disclaimer--license)

---

## Quick Start & Hardware Recommender

Query the audited catalog offline with the zero-dependency Python 3 CLI to see which models fit your GPU VRAM, Apple Silicon unified memory, or CPU RAM:

```bash
# 16 GB VRAM GPU (reserves 1.5 GB OS headroom + 1.5 GB KV cache by default)
python3 scripts/catalog.py recommend --vram 16

# 8 GB VRAM GPU, GGUF only, excluding gated Hugging Face repos
python3 scripts/catalog.py recommend --vram 8 --format GGUF --exclude-gated

# 64 GB Apple Silicon (2/3 unified memory pool) sorted by HF downloads
python3 scripts/catalog.py recommend --vram 64 --backend apple_silicon --quant Q8_0 --sort downloads
```

Need exact token-by-token KV-cache sizing for long contexts (`32K`–`256K`)? Use the interactive [Sovereign Local LLM Auditor](https://huggingface.co/spaces/ridloabelian/sovereign-local-llm-auditor).

---

## Sizing Methodology & Legend

- **Formula Estimate (Weights Only):** `round(params_b * bytes_per_weight * 1.15, 1)` where `Q4_K_M = 0.55`, `Q8_0 = 1.05`, and `FP16 = 2.00` bytes/parameter (includes a 15% overhead factor for metadata, embeddings, and runtime buffers). Add ~1–4 GB for KV cache depending on context length.
- **Actual Artifact Size:** Measured directly from Hugging Face Hub blob metadata:
  - For **GGUF** repos, multi-part shards are summed per quant (`Q4_K_M`, `Q4_K_P`, `UD-Q4_K_XL`, `AD-Q4_K`, `Q8_0`, `Q8_K_P`), while auxiliary files (`mmproj`, `mtp`, `FastMTP`, `imatrix`, `LoRA`, `experimental/`, `research/`) are excluded.
  - For **Safetensors / FP8 / JANG-MLX / PyTorch `.bin`** repos, only the primary model weights are measured (avoiding double-counting multi-iteration or pruned subdirectories).
- **MoE & Effective Parameters:**
  - `A3B`, `A4B`, `A2B`, `8x7B MoE`, `8x3B MoE`, `MoE` indicate Mixture-of-Experts models. **VRAM must still hold total parameters** (unless offloading experts to system RAM), while inference speed scales with active parameters per token.
  - `E2B` / `E4B` (Gemma 4) denote effective active parameters vs. full on-disk tensor totals (`4.65B` and `7.52B` including multimodal/embedding overhead).
- **`🔒` Gated Repo:** Free open-weight model on Hugging Face that requires accepting the model card terms (`auto` or `manual` approval) while logged into `hf auth login` before downloading.

---

## Summary by Hardware Tier

<!-- BEGIN:SUMMARY -->
**Catalog Snapshot (2026-12-05):** **54/54** live verified repositories · Formats: **23** Safetensors, **22** GGUF, **4** FP8, **4** PyTorch (.bin), **1** JANG/MLX · Gated (free request): **5** (`🔒`).

| Hardware Tier | Est. `Q4_K_M` Range | Models | Typical Hardware |
|---|---|---:|---|
| ≤ 8 GB VRAM | ≤ 8.0 GB | 16 | Entry GPUs (RTX 3060 8GB, 4060, 8GB Apple Silicon) |
| 12–16 GB VRAM (Sweet-Spot) | 8.1 – 16.0 GB | 7 | Mainstream GPUs (RTX 3060 12GB, 4060 Ti 16GB, 4080, 5070 Ti) |
| 24 GB VRAM | 16.1 – 24.0 GB | 19 | Prosumer GPUs (RTX 3090, 4090, 7900 XTX, 32GB Unified) |
| 32–48 GB VRAM | 24.1 – 48.0 GB | 3 | Workstation / Enthusiast (RTX 5090 32GB, A6000 48GB, 64GB Unified) |
| 64 GB+ Unified RAM / Multi-GPU | > 48.0 GB | 9 | Server / Multi-GPU / Mac Studio Ultra (96GB–512GB+ RAM) |
<!-- END:SUMMARY -->

---

## Models by Hardware Tier

<!-- BEGIN:TIERS -->
### ≤ 8 GB VRAM

*Entry GPUs (RTX 3060 8GB, 4060, 8GB Apple Silicon) — Estimated `Q4_K_M` weights: ≤ 8.0 GB (16 models).*

| # | Model | Params | Format | Actual Q4 / Native | Est. Q4_K_M | License | Notes |
|---:|---|---|---|---:|---:|---|---|
| 21 | [`HauhauCS/Qwen3.5-4B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-4B-Uncensored-HauhauCS-Aggressive) | 4.21B | GGUF | 2.7 GB (Q4_K_M) | ~2.7 GB | `apache-2.0` | — |
| 50 | [`HauhauCS/Gemma-4-E2B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Gemma-4-E2B-Uncensored-HauhauCS-Aggressive) | 4.65B (E2B) | GGUF | 3.5 GB (Q4_K_P) | ~2.9 GB | `gemma` | 4.65B total weights including multimodal/embedding overhead (2B effective active) |
| 37 | [`QuixiAI/WizardLM-7B-Uncensored`](https://huggingface.co/QuixiAI/WizardLM-7B-Uncensored) | 6.74B | PyTorch (.bin) | 13.5 GB (.bin) | ~4.3 GB | `other` | Legacy Llama-1 7B weights in PyTorch .bin format |
| 48 | [`georgesung/llama2_7b_chat_uncensored`](https://huggingface.co/georgesung/llama2_7b_chat_uncensored) | 6.74B | Safetensors | 26.9 GB (Safetensors) | ~4.3 GB | `other` | — |
| 38 | [`NousResearch/Hermes-2-Pro-Mistral-7B`](https://huggingface.co/NousResearch/Hermes-2-Pro-Mistral-7B) | 7.24B | Safetensors | 14.5 GB (Safetensors) | ~4.6 GB | `apache-2.0` | — |
| 13 | [`HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive) | 7.52B (E4B) | GGUF | 5.3 GB (Q4_K_M) | ~4.8 GB | `gemma` | 7.5B total weights including multimodal/embedding overhead (4B effective active) |
| 35 | [`NousResearch/Hermes-3-Llama-3.1-8B`](https://huggingface.co/NousResearch/Hermes-3-Llama-3.1-8B) | 8.03B | Safetensors | 16.1 GB (Safetensors) | ~5.1 GB | `llama3` | — |
| 36 | [`dphn/dolphin-2.9-llama3-8b`](https://huggingface.co/dphn/dolphin-2.9-llama3-8b) | 8.03B | Safetensors | 16.1 GB (Safetensors) | ~5.1 GB | `llama3` | — |
| 43 | [`NousResearch/Hermes-2-Pro-Llama-3-8B`](https://huggingface.co/NousResearch/Hermes-2-Pro-Llama-3-8B) | 8.03B | Safetensors | 16.1 GB (Safetensors) | ~5.1 GB | `llama3` | — |
| 46 | [`dphn/Dolphin3.0-Llama3.1-8B`](https://huggingface.co/dphn/Dolphin3.0-Llama3.1-8B) | 8.03B | Safetensors | 16.1 GB (Safetensors) | ~5.1 GB | `llama3.1` | — |
| 6 | [`HauhauCS/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive) | 8.95B | GGUF | 5.6 GB (Q4_K_M) | ~5.7 GB | `apache-2.0` | — |
| 51 | [`localgstar/Qwen3.5-9B-Uncensored`](https://huggingface.co/localgstar/Qwen3.5-9B-Uncensored) | 8.95B | GGUF | 5.6 GB (Q4_K_M) | ~5.7 GB | `apache-2.0` | GGUF mirror/re-upload of HauhauCS Qwen3.5-9B-Uncensored-Aggressive weights; fits 8GB-16GB VRAM |
| 53 | [`mradermacher/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-GGUF`](https://huggingface.co/mradermacher/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-GGUF) | 9.2B | GGUF | 5.8 GB (Q4_K_M) | ~5.8 GB | `apache-2.0` | Pre-quantized GGUF of xtools-at/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic |
| 1 | [`xtools-at/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic`](https://huggingface.co/xtools-at/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic) | 9.41B | Safetensors | 19.3 GB (Safetensors) | ~6.0 GB | `apache-2.0` | — |
| 8 | [`DavidAU/Qwen3.5-9B-The-Defiant-Fable-Uncensored-Heretic-NEO-IMATRIX-MAX-MTP`](https://huggingface.co/DavidAU/Qwen3.5-9B-The-Defiant-Fable-Uncensored-Heretic-NEO-IMATRIX-MAX-MTP) | 9.65B | Safetensors | 19.3 GB (Safetensors) | ~6.1 GB | `apache-2.0` | — |
| 31 | [`HauhauCS/Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced`](https://huggingface.co/HauhauCS/Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced) | 11.9B | GGUF | 7.4 GB (Q4_K_M) | ~7.5 GB | `gemma` | — |

### 12–16 GB VRAM (Sweet-Spot)

*Mainstream GPUs (RTX 3060 12GB, 4060 Ti 16GB, 4080, 5070 Ti) — Estimated `Q4_K_M` weights: 8.1 – 16.0 GB (7 models).*

| # | Model | Params | Format | Actual Q4 / Native | Est. Q4_K_M | License | Notes |
|---:|---|---|---|---:|---:|---|---|
| 30 | [`QuixiAI/WizardLM-13B-Uncensored`](https://huggingface.co/QuixiAI/WizardLM-13B-Uncensored) | 13.0B | PyTorch (.bin) | 26.0 GB (.bin) | ~8.2 GB | `other` | Legacy Llama-1 13B weights in PyTorch .bin format |
| 44 | [`NousResearch/Nous-Hermes-13b`](https://huggingface.co/NousResearch/Nous-Hermes-13b) | 13.0B | PyTorch (.bin) | 26.0 GB (.bin) | ~8.2 GB | `gpl` | Legacy Llama-1 13B weights in PyTorch .bin format |
| 29 | [`DavidAU/Llama-3.2-8X3B-MOE-Dark-Champion-Instruct-uncensored-abliterated-18.4B-GGUF`](https://huggingface.co/DavidAU/Llama-3.2-8X3B-MOE-Dark-Champion-Instruct-uncensored-abliterated-18.4B-GGUF) | 18.4B (8x3B MoE) | GGUF | 11.3 GB (Q4_K_M) | ~11.6 GB | `apache-2.0` | 18.4B total MoE parameters (corrected from earlier 3B mislabeling) |
| 52 | [`OS-Software/LFM2.5-24B-A2B-Uncensored-Heretic-GGUF`](https://huggingface.co/OS-Software/LFM2.5-24B-A2B-Uncensored-Heretic-GGUF) | 24.0B (A2B) | GGUF | 14.5 GB (Q4_K_M) | ~15.2 GB | `other` | Sparse MoE for 16GB VRAM (Q4_K_M 14.53 GB) |
| 25 | [`dphn/Dolphin-Mistral-24B-Venice-Edition`](https://huggingface.co/dphn/Dolphin-Mistral-24B-Venice-Edition) | 24.0B | Safetensors | 48.0 GB (Safetensors) | ~15.2 GB | `apache-2.0` | — |
| 18 | [`Jiunsong/supergemma4-26b-uncensored-gguf-v2`](https://huggingface.co/Jiunsong/supergemma4-26b-uncensored-gguf-v2) | 25.2B (A4B) | GGUF | 16.8 GB (Q4_K_M) | ~16.0 GB | `gemma` | Updated slug from deprecated -v to -v2 |
| 49 | [`HauhauCS/Gemma4-26B-A4B-QAT-Uncensored-HauhauCS-Balanced-MTP`](https://huggingface.co/HauhauCS/Gemma4-26B-A4B-QAT-Uncensored-HauhauCS-Balanced-MTP) | 25.2B (A4B) | GGUF | 16.8 GB (Q4_K_M) | ~16.0 GB | `gemma` | — |

### 24 GB VRAM

*Prosumer GPUs (RTX 3090, 4090, 7900 XTX, 32GB Unified) — Estimated `Q4_K_M` weights: 16.1 – 24.0 GB (19 models).*

| # | Model | Params | Format | Actual Q4 / Native | Est. Q4_K_M | License | Notes |
|---:|---|---|---|---:|---:|---|---|
| 17 | [`AtomicChat/Inkling-2-Mini-Uncensored-GGUF`](https://huggingface.co/AtomicChat/Inkling-2-Mini-Uncensored-GGUF) | 26.1B (MoE) | GGUF | 16.5 GB (AD-Q4_K) | ~16.5 GB | `apache-2.0` | — |
| 40 | [`orcarouter/Inkling-2-Mini-abliterated`](https://huggingface.co/orcarouter/Inkling-2-Mini-abliterated) 🔒 | 26.4B (MoE) | Safetensors | 53.5 GB (Safetensors) | ~16.7 GB | `apache-2.0` | — |
| 42 | [`OpenUncensored/Inkling-2-Mini-Uncensored`](https://huggingface.co/OpenUncensored/Inkling-2-Mini-Uncensored) | 26.4B (MoE) | FP8 | 20.2 GB (FP8) | ~16.7 GB | `apache-2.0` | — |
| 5 | [`HauhauCS/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF`](https://huggingface.co/HauhauCS/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF) | 26.9B | GGUF | 17.9 GB (Q4_K_P) | ~17.0 GB | `apache-2.0` | Override needed because HF API gguf.total reads FastMTP-32K (1.86B) draft file alphabetically first |
| 19 | [`0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored`](https://huggingface.co/0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored) | 26.9B | Safetensors | 53.8 GB (Safetensors) | ~17.0 GB | `apache-2.0` | — |
| 28 | [`HauhauCS/Qwen3.6-27B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.6-27B-Uncensored-HauhauCS-Aggressive) | 26.9B | GGUF | 17.5 GB (Q4_K_P) | ~17.0 GB | `apache-2.0` | — |
| 45 | [`DavidAU/Qwen3.6-27B-Heretic-Uncensored-FINETUNE-NEO-CODE-Di-IMatrix-MAX-GGUF`](https://huggingface.co/DavidAU/Qwen3.6-27B-Heretic-Uncensored-FINETUNE-NEO-CODE-Di-IMatrix-MAX-GGUF) | 26.9B | GGUF | 16.9 GB (Q4_K_M) | ~17.0 GB | `apache-2.0` | — |
| 10 | [`JonathanColetti/Qwen3.8-27B-Uncensored`](https://huggingface.co/JonathanColetti/Qwen3.8-27B-Uncensored) | 27.4B | Safetensors | 55.6 GB (Safetensors) | ~17.3 GB | `apache-2.0` | — |
| 2 | [`DavidAU/Qwen3.8-27B-TURBO-Fable-Cold-Fusion-735-882-Heretic-Uncensored-NM-DAU`](https://huggingface.co/DavidAU/Qwen3.8-27B-TURBO-Fable-Cold-Fusion-735-882-Heretic-Uncensored-NM-DAU) | 27.8B | Safetensors | 55.6 GB (Safetensors) | ~17.6 GB | `apache-2.0` | — |
| 4 | [`huihui-ai/Huihui-Qwen3.8-27B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-27B-abliterated) | 27.8B | Safetensors | 55.6 GB (Safetensors) | ~17.6 GB | `apache-2.0` | — |
| 7 | [`DavidAU/Qwen3.6-27B-Fable-Fusion-711-Uncensored-Heretic-NM-DAU-MTP`](https://huggingface.co/DavidAU/Qwen3.6-27B-Fable-Fusion-711-Uncensored-Heretic-NM-DAU-MTP) | 27.8B | Safetensors | 55.6 GB (Safetensors) | ~17.6 GB | `apache-2.0` | — |
| 9 | [`orcarouter/Qwen3.8-27B-Uncensored`](https://huggingface.co/orcarouter/Qwen3.8-27B-Uncensored) 🔒 | 27.8B | Safetensors | 55.6 GB (Safetensors) | ~17.6 GB | `apache-2.0` | — |
| 11 | [`dealignai/Gemma-4-31B-JANG_4M-CRACK`](https://huggingface.co/dealignai/Gemma-4-31B-JANG_4M-CRACK) | 30.7B | JANG/MLX | 22.7 GB (JANG/MLX) | ~19.4 GB | `gemma` | JANG_4M (4-bit MLX-style packed U32) weights; actual disk footprint ~22.7 GB |
| 54 | [`llmfan46/Gemma-4-Garnet-V2-31B-it-ultra-uncensored-heretic-GGUF`](https://huggingface.co/llmfan46/Gemma-4-Garnet-V2-31B-it-ultra-uncensored-heretic-GGUF) | 30.7B | GGUF | 18.7 GB (Q4_K_M) | ~19.4 GB | `apache-2.0` | Pre-quantized GGUF (24GB+ VRAM) |
| 32 | [`QuixiAI/Wizard-Vicuna-30B-Uncensored`](https://huggingface.co/QuixiAI/Wizard-Vicuna-30B-Uncensored) | 32.5B | PyTorch (.bin) | 130.1 GB (.bin) | ~20.6 GB | `other` | Legacy Llama-1 30B/33B (~32.5B) weights in PyTorch .bin format |
| 26 | [`llmfan46/Qwen3-VL-32B-Instruct-ultra-uncensored-heretic`](https://huggingface.co/llmfan46/Qwen3-VL-32B-Instruct-ultra-uncensored-heretic) | 33.4B | Safetensors | 66.7 GB (Safetensors) | ~21.1 GB | `apache-2.0` | Vision-language (multimodal) model |
| 3 | [`HauhauCS/Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive) | 34.7B (A3B) | GGUF | 21.2 GB (Q4_K_M) | ~21.9 GB | `apache-2.0` | — |
| 14 | [`HauhauCS/Qwen3.5-35B-A3B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-35B-A3B-Uncensored-HauhauCS-Aggressive) | 34.7B (A3B) | GGUF | 21.2 GB (Q4_K_M) | ~21.9 GB | `apache-2.0` | — |
| 47 | [`huihui-ai/Huihui-Qwen3.5-35B-A3B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-35B-A3B-abliterated) | 36.0B (A3B) | Safetensors | 71.9 GB (Safetensors) | ~22.7 GB | `apache-2.0` | — |

### 32–48 GB VRAM

*Workstation / Enthusiast (RTX 5090 32GB, A6000 48GB, 64GB Unified) — Estimated `Q4_K_M` weights: 24.1 – 48.0 GB (3 models).*

| # | Model | Params | Format | Actual Q4 / Native | Est. Q4_K_M | License | Notes |
|---:|---|---|---|---:|---:|---|---|
| 24 | [`DavidAU/Qwen3.6-40B-Claude-4.6-Opus-Deckard-Heretic-Uncensored-Thinking`](https://huggingface.co/DavidAU/Qwen3.6-40B-Claude-4.6-Opus-Deckard-Heretic-Uncensored-Thinking) | 39.5B | Safetensors | 79.1 GB (Safetensors) | ~25.0 GB | `apache-2.0` | — |
| 15 | [`dphn/dolphin-2.5-mixtral-8x7b`](https://huggingface.co/dphn/dolphin-2.5-mixtral-8x7b) | 46.7B (8x7B MoE) | Safetensors | 93.4 GB (Safetensors) | ~29.5 GB | `apache-2.0` | — |
| 41 | [`NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO`](https://huggingface.co/NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO) | 46.7B (8x7B MoE) | Safetensors | 93.4 GB (Safetensors) | ~29.5 GB | `apache-2.0` | — |

### 64 GB+ Unified RAM / Multi-GPU

*Server / Multi-GPU / Mac Studio Ultra (96GB–512GB+ RAM) — Estimated `Q4_K_M` weights: > 48.0 GB (9 models).*

| # | Model | Params | Format | Actual Q4 / Native | Est. Q4_K_M | License | Notes |
|---:|---|---|---|---:|---:|---|---|
| 16 | [`SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF`](https://huggingface.co/SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF) | 176.9B (MoE) | GGUF | 66.8 GB (Q2_0 min) | ~111.9 GB | `apache-2.0` | — |
| 12 | [`orcarouter/Qwen3.8-Flash-Next-Uncensored`](https://huggingface.co/orcarouter/Qwen3.8-Flash-Next-Uncensored) 🔒 | 180.0B (MoE) | Safetensors | 360.0 GB (Safetensors) | ~113.9 GB | `apache-2.0` | — |
| 39 | [`huihui-ai/Huihui-GLM-5.3-Flash-abliterated-GGUF`](https://huggingface.co/huihui-ai/Huihui-GLM-5.3-Flash-abliterated-GGUF) | 320.8B (MoE) | GGUF | 199.7 GB (UD-Q4_K_XL) | ~202.9 GB | `mit` | — |
| 27 | [`AtomicChat/DeepSeek-V4.1-Flash-1017-Uncensored-GSQ-RCO-GGUF`](https://huggingface.co/AtomicChat/DeepSeek-V4.1-Flash-1017-Uncensored-GSQ-RCO-GGUF) | 551.9B (MoE) | GGUF | 120.7 GB (IQ1_M min) | ~349.1 GB | `mit` | — |
| 34 | [`orcarouter/DeepSeek-V4.1-Flash-1017-abliterated-GGUF`](https://huggingface.co/orcarouter/DeepSeek-V4.1-Flash-1017-abliterated-GGUF) 🔒 | 748.5B (MoE) | GGUF | 224.6 GB (Mix-128G min) | ~473.4 GB | `mit` | — |
| 22 | [`dealignai/GLM-5.3-CYBERSECURITY-FP8`](https://huggingface.co/dealignai/GLM-5.3-CYBERSECURITY-FP8) | 753.3B (MoE) | FP8 | 755.6 GB (FP8) | ~476.5 GB | `mit` | — |
| 33 | [`audnai/penclaw-GLM-5.3-abliterated`](https://huggingface.co/audnai/penclaw-GLM-5.3-abliterated) 🔒 | 753.3B (MoE) | Safetensors | 1506.7 GB (Safetensors) | ~476.5 GB | `other` | Multi-iteration Safetensors checkpoints in iter* subdirectories |
| 20 | [`dealignai/DeepSeek-V4.1-Flash-1017-UNCENSORED-FP8`](https://huggingface.co/dealignai/DeepSeek-V4.1-Flash-1017-UNCENSORED-FP8) | 763.2B (MoE) | FP8 | 510.3 GB (FP8) | ~482.7 GB | `mit` | — |
| 23 | [`dealignai/DeepSeek-V4.1-Flash-UNCENSORED-FP8`](https://huggingface.co/dealignai/DeepSeek-V4.1-Flash-UNCENSORED-FP8) | 763.2B (MoE) | FP8 | 510.3 GB (FP8) | ~482.7 GB | `mit` | — |
<!-- END:TIERS -->

---

## Complete Indexed Catalog

All **54 unique curated models** ordered by original catalog index (with `#18` updated to `-v2` and the duplicate entry removed):

<!-- BEGIN:FULL_CATALOG -->
| # | Model | Params | Format | Actual Artifact | Est. Q4_K_M | Est. Q8_0 | Est. FP16 | License |
|---:|---|---|---|---:|---:|---:|---:|---|
| 1 | [`xtools-at/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic`](https://huggingface.co/xtools-at/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic) | 9.41B | Safetensors | 19.3 GB (Safetensors) | ~6.0 GB | ~11.4 GB | ~21.6 GB | `apache-2.0` |
| 2 | [`DavidAU/Qwen3.8-27B-TURBO-Fable-Cold-Fusion-735-882-Heretic-Uncensored-NM-DAU`](https://huggingface.co/DavidAU/Qwen3.8-27B-TURBO-Fable-Cold-Fusion-735-882-Heretic-Uncensored-NM-DAU) | 27.8B | Safetensors | 55.6 GB (Safetensors) | ~17.6 GB | ~33.5 GB | ~63.9 GB | `apache-2.0` |
| 3 | [`HauhauCS/Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive) | 34.7B (A3B) | GGUF | 21.2 GB (Q4_K_M) · 43.6 GB (Q8_K_P) | ~21.9 GB | ~41.9 GB | ~79.7 GB | `apache-2.0` |
| 4 | [`huihui-ai/Huihui-Qwen3.8-27B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-27B-abliterated) | 27.8B | Safetensors | 55.6 GB (Safetensors) | ~17.6 GB | ~33.5 GB | ~63.9 GB | `apache-2.0` |
| 5 | [`HauhauCS/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF`](https://huggingface.co/HauhauCS/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF) | 26.9B | GGUF | 17.9 GB (Q4_K_P) · 31.5 GB (Q8_K_P) | ~17.0 GB | ~32.5 GB | ~61.9 GB | `apache-2.0` |
| 6 | [`HauhauCS/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive) | 8.95B | GGUF | 5.6 GB (Q4_K_M) · 9.5 GB (Q8_0) | ~5.7 GB | ~10.8 GB | ~20.6 GB | `apache-2.0` |
| 7 | [`DavidAU/Qwen3.6-27B-Fable-Fusion-711-Uncensored-Heretic-NM-DAU-MTP`](https://huggingface.co/DavidAU/Qwen3.6-27B-Fable-Fusion-711-Uncensored-Heretic-NM-DAU-MTP) | 27.8B | Safetensors | 55.6 GB (Safetensors) | ~17.6 GB | ~33.5 GB | ~63.9 GB | `apache-2.0` |
| 8 | [`DavidAU/Qwen3.5-9B-The-Defiant-Fable-Uncensored-Heretic-NEO-IMATRIX-MAX-MTP`](https://huggingface.co/DavidAU/Qwen3.5-9B-The-Defiant-Fable-Uncensored-Heretic-NEO-IMATRIX-MAX-MTP) | 9.65B | Safetensors | 19.3 GB (Safetensors) | ~6.1 GB | ~11.7 GB | ~22.2 GB | `apache-2.0` |
| 9 | [`orcarouter/Qwen3.8-27B-Uncensored`](https://huggingface.co/orcarouter/Qwen3.8-27B-Uncensored) 🔒 | 27.8B | Safetensors | 55.6 GB (Safetensors) | ~17.6 GB | ~33.5 GB | ~63.9 GB | `apache-2.0` |
| 10 | [`JonathanColetti/Qwen3.8-27B-Uncensored`](https://huggingface.co/JonathanColetti/Qwen3.8-27B-Uncensored) | 27.4B | Safetensors | 55.6 GB (Safetensors) | ~17.3 GB | ~33.0 GB | ~62.9 GB | `apache-2.0` |
| 11 | [`dealignai/Gemma-4-31B-JANG_4M-CRACK`](https://huggingface.co/dealignai/Gemma-4-31B-JANG_4M-CRACK) | 30.7B | JANG/MLX | 22.7 GB (JANG/MLX) | ~19.4 GB | ~37.1 GB | ~70.6 GB | `gemma` |
| 12 | [`orcarouter/Qwen3.8-Flash-Next-Uncensored`](https://huggingface.co/orcarouter/Qwen3.8-Flash-Next-Uncensored) 🔒 | 180.0B (MoE) | Safetensors | 360.0 GB (Safetensors) | ~113.9 GB | ~217.3 GB | ~414.0 GB | `apache-2.0` |
| 13 | [`HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive) | 7.52B (E4B) | GGUF | 5.3 GB (Q4_K_M) · 8.1 GB (Q8_K_P) | ~4.8 GB | ~9.1 GB | ~17.3 GB | `gemma` |
| 14 | [`HauhauCS/Qwen3.5-35B-A3B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-35B-A3B-Uncensored-HauhauCS-Aggressive) | 34.7B (A3B) | GGUF | 21.2 GB (Q4_K_M) · 36.9 GB (Q8_0) | ~21.9 GB | ~41.9 GB | ~79.7 GB | `apache-2.0` |
| 15 | [`dphn/dolphin-2.5-mixtral-8x7b`](https://huggingface.co/dphn/dolphin-2.5-mixtral-8x7b) | 46.7B (8x7B MoE) | Safetensors | 93.4 GB (Safetensors) | ~29.5 GB | ~56.4 GB | ~107.4 GB | `apache-2.0` |
| 16 | [`SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF`](https://huggingface.co/SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF) | 176.9B (MoE) | GGUF | 66.8 GB (Q2_0 min) | ~111.9 GB | ~213.7 GB | ~407.0 GB | `apache-2.0` |
| 17 | [`AtomicChat/Inkling-2-Mini-Uncensored-GGUF`](https://huggingface.co/AtomicChat/Inkling-2-Mini-Uncensored-GGUF) | 26.1B (MoE) | GGUF | 16.5 GB (AD-Q4_K) · 27.8 GB (Q8_0) | ~16.5 GB | ~31.5 GB | ~60.0 GB | `apache-2.0` |
| 18 | [`Jiunsong/supergemma4-26b-uncensored-gguf-v2`](https://huggingface.co/Jiunsong/supergemma4-26b-uncensored-gguf-v2) | 25.2B (A4B) | GGUF | 16.8 GB (Q4_K_M) | ~16.0 GB | ~30.5 GB | ~58.0 GB | `gemma` |
| 19 | [`0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored`](https://huggingface.co/0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored) | 26.9B | Safetensors | 53.8 GB (Safetensors) | ~17.0 GB | ~32.5 GB | ~61.9 GB | `apache-2.0` |
| 20 | [`dealignai/DeepSeek-V4.1-Flash-1017-UNCENSORED-FP8`](https://huggingface.co/dealignai/DeepSeek-V4.1-Flash-1017-UNCENSORED-FP8) | 763.2B (MoE) | FP8 | 510.3 GB (FP8) | ~482.7 GB | ~921.6 GB | ~1755.4 GB | `mit` |
| 21 | [`HauhauCS/Qwen3.5-4B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-4B-Uncensored-HauhauCS-Aggressive) | 4.21B | GGUF | 2.7 GB (Q4_K_M) · 4.5 GB (Q8_0) | ~2.7 GB | ~5.1 GB | ~9.7 GB | `apache-2.0` |
| 22 | [`dealignai/GLM-5.3-CYBERSECURITY-FP8`](https://huggingface.co/dealignai/GLM-5.3-CYBERSECURITY-FP8) | 753.3B (MoE) | FP8 | 755.6 GB (FP8) | ~476.5 GB | ~909.6 GB | ~1732.7 GB | `mit` |
| 23 | [`dealignai/DeepSeek-V4.1-Flash-UNCENSORED-FP8`](https://huggingface.co/dealignai/DeepSeek-V4.1-Flash-UNCENSORED-FP8) | 763.2B (MoE) | FP8 | 510.3 GB (FP8) | ~482.7 GB | ~921.6 GB | ~1755.4 GB | `mit` |
| 24 | [`DavidAU/Qwen3.6-40B-Claude-4.6-Opus-Deckard-Heretic-Uncensored-Thinking`](https://huggingface.co/DavidAU/Qwen3.6-40B-Claude-4.6-Opus-Deckard-Heretic-Uncensored-Thinking) | 39.5B | Safetensors | 79.1 GB (Safetensors) | ~25.0 GB | ~47.7 GB | ~90.9 GB | `apache-2.0` |
| 25 | [`dphn/Dolphin-Mistral-24B-Venice-Edition`](https://huggingface.co/dphn/Dolphin-Mistral-24B-Venice-Edition) | 24.0B | Safetensors | 48.0 GB (Safetensors) | ~15.2 GB | ~29.0 GB | ~55.2 GB | `apache-2.0` |
| 26 | [`llmfan46/Qwen3-VL-32B-Instruct-ultra-uncensored-heretic`](https://huggingface.co/llmfan46/Qwen3-VL-32B-Instruct-ultra-uncensored-heretic) | 33.4B | Safetensors | 66.7 GB (Safetensors) | ~21.1 GB | ~40.3 GB | ~76.7 GB | `apache-2.0` |
| 27 | [`AtomicChat/DeepSeek-V4.1-Flash-1017-Uncensored-GSQ-RCO-GGUF`](https://huggingface.co/AtomicChat/DeepSeek-V4.1-Flash-1017-Uncensored-GSQ-RCO-GGUF) | 551.9B (MoE) | GGUF | 120.7 GB (IQ1_M min) | ~349.1 GB | ~666.4 GB | ~1269.3 GB | `mit` |
| 28 | [`HauhauCS/Qwen3.6-27B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.6-27B-Uncensored-HauhauCS-Aggressive) | 26.9B | GGUF | 17.5 GB (Q4_K_P) · 32.0 GB (Q8_K_P) | ~17.0 GB | ~32.5 GB | ~61.9 GB | `apache-2.0` |
| 29 | [`DavidAU/Llama-3.2-8X3B-MOE-Dark-Champion-Instruct-uncensored-abliterated-18.4B-GGUF`](https://huggingface.co/DavidAU/Llama-3.2-8X3B-MOE-Dark-Champion-Instruct-uncensored-abliterated-18.4B-GGUF) | 18.4B (8x3B MoE) | GGUF | 11.3 GB (Q4_K_M) · 19.6 GB (Q8_0) | ~11.6 GB | ~22.2 GB | ~42.3 GB | `apache-2.0` |
| 30 | [`QuixiAI/WizardLM-13B-Uncensored`](https://huggingface.co/QuixiAI/WizardLM-13B-Uncensored) | 13.0B | PyTorch (.bin) | 26.0 GB (.bin) | ~8.2 GB | ~15.7 GB | ~29.9 GB | `other` |
| 31 | [`HauhauCS/Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced`](https://huggingface.co/HauhauCS/Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced) | 11.9B | GGUF | 7.4 GB (Q4_K_M) | ~7.5 GB | ~14.4 GB | ~27.4 GB | `gemma` |
| 32 | [`QuixiAI/Wizard-Vicuna-30B-Uncensored`](https://huggingface.co/QuixiAI/Wizard-Vicuna-30B-Uncensored) | 32.5B | PyTorch (.bin) | 130.1 GB (.bin) | ~20.6 GB | ~39.2 GB | ~74.8 GB | `other` |
| 33 | [`audnai/penclaw-GLM-5.3-abliterated`](https://huggingface.co/audnai/penclaw-GLM-5.3-abliterated) 🔒 | 753.3B (MoE) | Safetensors | 1506.7 GB (Safetensors) | ~476.5 GB | ~909.6 GB | ~1732.7 GB | `other` |
| 34 | [`orcarouter/DeepSeek-V4.1-Flash-1017-abliterated-GGUF`](https://huggingface.co/orcarouter/DeepSeek-V4.1-Flash-1017-abliterated-GGUF) 🔒 | 748.5B (MoE) | GGUF | 224.6 GB (Mix-128G min) | ~473.4 GB | ~903.8 GB | ~1721.5 GB | `mit` |
| 35 | [`NousResearch/Hermes-3-Llama-3.1-8B`](https://huggingface.co/NousResearch/Hermes-3-Llama-3.1-8B) | 8.03B | Safetensors | 16.1 GB (Safetensors) | ~5.1 GB | ~9.7 GB | ~18.5 GB | `llama3` |
| 36 | [`dphn/dolphin-2.9-llama3-8b`](https://huggingface.co/dphn/dolphin-2.9-llama3-8b) | 8.03B | Safetensors | 16.1 GB (Safetensors) | ~5.1 GB | ~9.7 GB | ~18.5 GB | `llama3` |
| 37 | [`QuixiAI/WizardLM-7B-Uncensored`](https://huggingface.co/QuixiAI/WizardLM-7B-Uncensored) | 6.74B | PyTorch (.bin) | 13.5 GB (.bin) | ~4.3 GB | ~8.1 GB | ~15.5 GB | `other` |
| 38 | [`NousResearch/Hermes-2-Pro-Mistral-7B`](https://huggingface.co/NousResearch/Hermes-2-Pro-Mistral-7B) | 7.24B | Safetensors | 14.5 GB (Safetensors) | ~4.6 GB | ~8.7 GB | ~16.7 GB | `apache-2.0` |
| 39 | [`huihui-ai/Huihui-GLM-5.3-Flash-abliterated-GGUF`](https://huggingface.co/huihui-ai/Huihui-GLM-5.3-Flash-abliterated-GGUF) | 320.8B (MoE) | GGUF | 199.7 GB (UD-Q4_K_XL) | ~202.9 GB | ~387.3 GB | ~737.7 GB | `mit` |
| 40 | [`orcarouter/Inkling-2-Mini-abliterated`](https://huggingface.co/orcarouter/Inkling-2-Mini-abliterated) 🔒 | 26.4B (MoE) | Safetensors | 53.5 GB (Safetensors) | ~16.7 GB | ~31.9 GB | ~60.7 GB | `apache-2.0` |
| 41 | [`NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO`](https://huggingface.co/NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO) | 46.7B (8x7B MoE) | Safetensors | 93.4 GB (Safetensors) | ~29.5 GB | ~56.4 GB | ~107.4 GB | `apache-2.0` |
| 42 | [`OpenUncensored/Inkling-2-Mini-Uncensored`](https://huggingface.co/OpenUncensored/Inkling-2-Mini-Uncensored) | 26.4B (MoE) | FP8 | 20.2 GB (FP8) | ~16.7 GB | ~31.9 GB | ~60.7 GB | `apache-2.0` |
| 43 | [`NousResearch/Hermes-2-Pro-Llama-3-8B`](https://huggingface.co/NousResearch/Hermes-2-Pro-Llama-3-8B) | 8.03B | Safetensors | 16.1 GB (Safetensors) | ~5.1 GB | ~9.7 GB | ~18.5 GB | `llama3` |
| 44 | [`NousResearch/Nous-Hermes-13b`](https://huggingface.co/NousResearch/Nous-Hermes-13b) | 13.0B | PyTorch (.bin) | 26.0 GB (.bin) | ~8.2 GB | ~15.7 GB | ~29.9 GB | `gpl` |
| 45 | [`DavidAU/Qwen3.6-27B-Heretic-Uncensored-FINETUNE-NEO-CODE-Di-IMatrix-MAX-GGUF`](https://huggingface.co/DavidAU/Qwen3.6-27B-Heretic-Uncensored-FINETUNE-NEO-CODE-Di-IMatrix-MAX-GGUF) | 26.9B | GGUF | 16.9 GB (Q4_K_M) · 29.9 GB (Q8_0) | ~17.0 GB | ~32.5 GB | ~61.9 GB | `apache-2.0` |
| 46 | [`dphn/Dolphin3.0-Llama3.1-8B`](https://huggingface.co/dphn/Dolphin3.0-Llama3.1-8B) | 8.03B | Safetensors | 16.1 GB (Safetensors) | ~5.1 GB | ~9.7 GB | ~18.5 GB | `llama3.1` |
| 47 | [`huihui-ai/Huihui-Qwen3.5-35B-A3B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-35B-A3B-abliterated) | 36.0B (A3B) | Safetensors | 71.9 GB (Safetensors) | ~22.7 GB | ~43.4 GB | ~82.7 GB | `apache-2.0` |
| 48 | [`georgesung/llama2_7b_chat_uncensored`](https://huggingface.co/georgesung/llama2_7b_chat_uncensored) | 6.74B | Safetensors | 26.9 GB (Safetensors) | ~4.3 GB | ~8.1 GB | ~15.5 GB | `other` |
| 49 | [`HauhauCS/Gemma4-26B-A4B-QAT-Uncensored-HauhauCS-Balanced-MTP`](https://huggingface.co/HauhauCS/Gemma4-26B-A4B-QAT-Uncensored-HauhauCS-Balanced-MTP) | 25.2B (A4B) | GGUF | 16.8 GB (Q4_K_M) | ~16.0 GB | ~30.5 GB | ~58.0 GB | `gemma` |
| 50 | [`HauhauCS/Gemma-4-E2B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Gemma-4-E2B-Uncensored-HauhauCS-Aggressive) | 4.65B (E2B) | GGUF | 3.5 GB (Q4_K_P) · 5.0 GB (Q8_K_P) | ~2.9 GB | ~5.6 GB | ~10.7 GB | `gemma` |
| 51 | [`localgstar/Qwen3.5-9B-Uncensored`](https://huggingface.co/localgstar/Qwen3.5-9B-Uncensored) | 8.95B | GGUF | 5.6 GB (Q4_K_M) · 9.5 GB (Q8_0) | ~5.7 GB | ~10.8 GB | ~20.6 GB | `apache-2.0` |
| 52 | [`OS-Software/LFM2.5-24B-A2B-Uncensored-Heretic-GGUF`](https://huggingface.co/OS-Software/LFM2.5-24B-A2B-Uncensored-Heretic-GGUF) | 24.0B (A2B) | GGUF | 14.5 GB (Q4_K_M) · 25.5 GB (Q8_0) | ~15.2 GB | ~28.9 GB | ~55.1 GB | `other` |
| 53 | [`mradermacher/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-GGUF`](https://huggingface.co/mradermacher/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-GGUF) | 9.2B | GGUF | 5.8 GB (Q4_K_M) · 9.8 GB (Q8_0) | ~5.8 GB | ~11.1 GB | ~21.2 GB | `apache-2.0` |
| 54 | [`llmfan46/Gemma-4-Garnet-V2-31B-it-ultra-uncensored-heretic-GGUF`](https://huggingface.co/llmfan46/Gemma-4-Garnet-V2-31B-it-ultra-uncensored-heretic-GGUF) | 30.7B | GGUF | 18.7 GB (Q4_K_M) · 32.6 GB (Q8_0) | ~19.4 GB | ~37.1 GB | ~70.6 GB | `apache-2.0` |
<!-- END:FULL_CATALOG -->

---

## Local Inference Runtimes

- [llama.cpp](https://github.com/ggml-org/llama.cpp) — Reference C/C++ inference engine and `GGUF` runtime for CUDA, Metal, Vulkan, ROCm, and CPU.
- [Ollama](https://github.com/ollama/ollama) — Local model runner with OpenAI-compatible REST API and single-command `GGUF` management.
- [LM Studio](https://lmstudio.ai/) — Desktop GUI and local server for `GGUF` and `MLX` models with VRAM layer-offloading controls.
- [vLLM](https://github.com/vllm-project/vllm) — High-throughput paged-attention server for `FP16` and `FP8` Safetensors deployments.
- [MLX-LM](https://github.com/ml-explore/mlx-lm) — Apple Silicon native framework for `MLX` / `JANG` quantized weights.
- [KoboldCpp](https://github.com/LostRuins/koboldcpp) — Single-binary `GGUF` inference tool with context shifting and multimodal (`mmproj`) support.

---

## Related

- [Sovereign Local LLM Auditor (HF Space)](https://huggingface.co/spaces/ridloabelian/sovereign-local-llm-auditor)
- [Halal-Calibrated Alignment Bench (HF Space)](https://huggingface.co/spaces/ridloabelian/halal-calibrated-alignment-bench)
- [Abliterated & Uncensored Models Collection (HF)](https://huggingface.co/collections/ridloabelian/abliterated-and-uncensored-models-alignment-research-6b122c1dafe47f238e955704)
- [Catalog Audit & Verification Report](CATALOG_AUDIT.md)

---

## Disclaimer & License

- **Alignment Research & Evaluation Notice:** Models listed here are cataloged strictly for open-weight alignment research, refusal-ablation analysis, and local hardware sizing. Listing does not imply endorsement of model outputs, safety posture, or upstream weights. Always inspect the upstream model card, license terms, and SHA256/safetensors integrity before local execution.
- **License:** Catalog metadata, scripts, and documentation in this repository are released under [CC0 1.0 Universal](LICENSE). Upstream model weights retain their respective licenses (`apache-2.0`, `mit`, `gemma`, `llama3`, `gpl`, or `other`).
