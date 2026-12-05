# Contributing

Contributions are welcome via pull requests. This repository is data-driven: `data/models.json` is the single source of truth, and `README.md`, `CATALOG_AUDIT.md`, and `data/models.csv` are deterministically rendered by `scripts/catalog.py`.

## Entry Criteria

- **Public Open Weights:** The model must be publicly hosted on Hugging Face (`huggingface.co/<owner>/<repo>`) and accessible without special commercial purchase. Gated repos (`gated: auto` or `gated: manual`) are permitted if free to request, and are marked with a `🔒` badge.
- **Provenance:** Must be an uncensored, abliterated, heretic, or alignment-research open-weight model (or a verified pre-quantized GGUF/FP8/MLX variant with clear lineage).
- **Upstream License:** License metadata must be declared on the model card/API (or explicitly recorded as `other` when upstream omits an SPDX identifier).
- **No Duplicates:** Avoid duplicating the same repository across sections. Community re-uploads/mirrors should only be added when they provide distinct quantization/packaging value and must note their upstream relationship.
- **Accurate Sizing:** Do not fabricate parameter counts. Leave `params_b_override` unset unless Hugging Face API metadata is missing or demonstrably wrong (for example, legacy `.bin`-only repos or GGUF repos where an auxiliary MTP draft file shadows the main model weight count).

## Pull Request Workflow

1. Add or update the entry in `data/models.json` (minimum required fields: `id`, `source_group`, `curated_source`; optional fields: `params_b_override`, `active_params_label`, `notes`).
2. Sync live metadata from the Hugging Face Hub API for the entry:
   ```bash
   python3 scripts/catalog.py sync --only owner/model-repo
   ```
3. Regenerate `README.md`, `CATALOG_AUDIT.md`, and `data/models.csv`:
   ```bash
   python3 scripts/catalog.py render
   ```
4. Verify schema integrity, rendered consistency, and unit tests:
   ```bash
   python3 scripts/catalog.py check
   python3 -m unittest discover -s tests -v
   ```
5. Commit changes to `data/models.json`, `data/models.csv`, `README.md`, and `CATALOG_AUDIT.md` together.

## Sizing Methodology

- **Formula estimate:** `round(params_b * bytes_per_weight * 1.15, 1)` where `Q4_K_M = 0.55`, `Q8_0 = 1.05`, and `FP16 = 2.00` bytes per parameter (15% runtime/metadata overhead, weights only).
- **Actual GGUF sizes:** When a repository hosts GGUF files, `scripts/catalog.py` measures actual artifact byte sizes (summing multi-part shards and excluding `mmproj`, `mtp`, `imatrix`, `lora`, `experimental/`, and `research/` files).
- **KV-cache headroom:** Add ~1–4 GB for KV cache depending on context length and batch size, or use [Sovereign Local LLM Auditor](https://huggingface.co/spaces/ridloabelian/sovereign-local-llm-auditor).

## License

By contributing to this catalog, you agree that your contributions are dedicated to the public domain under [CC0 1.0 Universal](LICENSE).
