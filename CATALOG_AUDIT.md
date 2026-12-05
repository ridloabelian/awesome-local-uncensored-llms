# Catalog Audit

Automated live metadata verification for all repositories listed in [`README.md`](README.md) and [`data/models.json`](data/models.json).

## Scope & Governance

- **Source of Truth:** Every entry in `data/models.json` is queried against `https://huggingface.co/api/models/<id>?blobs=true` using `scripts/catalog.py sync`.
- **Verification Scope:** Confirms repository availability (`HTTP 200`), gated access status (`false` / `auto` / `manual`), upstream license declaration, architecture metadata, parameter counts, and real artifact file sizes (`GGUF` quant shards, `Safetensors`, `FP8`, `JANG/MLX`, or legacy `.bin`).
- **Non-Endorsement:** Availability and download counts are operational liveness signals only—not safety, capability, or security endorsements.
- **Re-Audit Cadence:** Checked on every pull request (offline consistency check) and weekly via GitHub Actions (`catalog-audit.yml`).

## Key Corrections Applied (2026-12-05 Baseline Upgrade)

1. **Replaced Broken Link (#18):** `Jiunsong/supergemma4-26b-uncensored-gguf-v` returned `HTTP 401`; updated to the active successor [`Jiunsong/supergemma4-26b-uncensored-gguf-v2`](https://huggingface.co/Jiunsong/supergemma4-26b-uncensored-gguf-v2) (`25.2B` total / `A4B`, `16.8 GB` `Q4_K_M`).
2. **Resolved 13 `Check repo` Rows:** All previously unsized repositories (`Qwen3.8-Flash-Next`, `Inkling-2-Mini`, `DeepSeek-V4.1-Flash`, `GLM-5.3`, `GLM-5.3-Flash`, and `llama2_7b_chat_uncensored`) now have verified parameter counts, formats, and real artifact footprints.
3. **Corrected Parameter & Sizing Bugs:**
   - `DavidAU/Llama-3.2-8X3B-MOE-Dark-Champion-Instruct-uncensored-abliterated-18.4B-GGUF`: corrected from `3B` (`~1.9 GB`) to `18.4B` (`8x3B MoE`, `11.3 GB` actual `Q4_K_M` / `~11.6 GB` est.).
   - `HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive`: corrected from `4B` (`~2.5 GB`) to `7.52B` total on-disk parameters (`E4B` effective, `5.3 GB` actual `Q4_K_M`).
   - `HauhauCS/Gemma-4-E2B-Uncensored-HauhauCS-Aggressive`: corrected from `2B` (`~1.3 GB`) to `4.65B` total on-disk parameters (`E2B` effective, `3.5 GB` actual `Q4_K_P`).
   - `HauhauCS/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF`: prevented `FastMTP-32K` (`1.86B`) draft file from shadowing the `26.9B` main weights.
   - `dealignai/Gemma-4-31B-JANG_4M-CRACK`: documented full `30.7B` base parameter equivalent alongside its `22.7 GB` packed 4-bit JANG/MLX disk footprint.
4. **Deduplicated Additions:** Removed the duplicate `dealignai/DeepSeek-V4.1-Flash-1017-UNCENSORED-FP8` row from the additions block (already `#20` in core), leaving **54 unique models**.
5. **Marked Gated & Mirror Repos:** Flagged the `5` gated Hugging Face models (`auto` / `manual` approval) with `🔒`, and annotated `localgstar/Qwen3.5-9B-Uncensored` as a GGUF re-upload of HauhauCS Qwen3.5-9B weights.

## Live Audit Summary

<!-- BEGIN:AUDIT_STATS -->
| Metric | Value |
|---|---|
| Audit Timestamp (UTC) | `2026-12-05T23:52:02Z` (date: `2026-12-05`) |
| Total Curated Repositories | 54 |
| Accessible (`HTTP 200`) | 54 |
| Errors / Unreachable | 0 |
| Gated (`auto` / `manual`) | 5 |
| Combined HF Downloads (30d) | 14,951,218 |
| Combined HF Likes | 39,709 |
<!-- END:AUDIT_STATS -->

## Full Live Audit Matrix

<!-- BEGIN:AUDIT_TABLE -->
| # | Repository | Status | Format | Params | Est. Q4_K_M | Native / GGUF | Gated | License | Downloads | Likes | Last Modified |
|---:|---|---|---|---:|---:|---:|---|---|---:|---:|---|
| 1 | [`xtools-at/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic`](https://huggingface.co/xtools-at/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic) | OK | Safetensors | 9.41B | ~6.0 GB | 19.3 GB (Safetensors) | `false` | `apache-2.0` | 51,803 | 2,415 | 2026-11-12 |
| 2 | [`DavidAU/Qwen3.8-27B-TURBO-Fable-Cold-Fusion-735-882-Heretic-Uncensored-NM-DAU`](https://huggingface.co/DavidAU/Qwen3.8-27B-TURBO-Fable-Cold-Fusion-735-882-Heretic-Uncensored-NM-DAU) | OK | Safetensors | 27.8B | ~17.6 GB | 55.6 GB (Safetensors) | `false` | `apache-2.0` | 5,649 | 299 | 2026-11-09 |
| 3 | [`HauhauCS/Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive) | OK | GGUF | 34.7B (A3B) | ~21.9 GB | 21.2 GB (Q4_K_M) · 43.6 GB (Q8_K_P) | `false` | `apache-2.0` | 1,381,814 | 4,187 | 2026-04-17 |
| 4 | [`huihui-ai/Huihui-Qwen3.8-27B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-27B-abliterated) | OK | Safetensors | 27.8B | ~17.6 GB | 55.6 GB (Safetensors) | `false` | `apache-2.0` | 211,565 | 875 | 2026-08-24 |
| 5 | [`HauhauCS/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF`](https://huggingface.co/HauhauCS/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF) | OK | GGUF | 26.9B | ~17.0 GB | 17.9 GB (Q4_K_P) · 31.5 GB (Q8_K_P) | `false` | `apache-2.0` | 1,267,032 | 2,450 | 2026-08-17 |
| 6 | [`HauhauCS/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive) | OK | GGUF | 8.95B | ~5.7 GB | 5.6 GB (Q4_K_M) · 9.5 GB (Q8_0) | `false` | `apache-2.0` | 628,566 | 2,628 | 2026-06-05 |
| 7 | [`DavidAU/Qwen3.6-27B-Fable-Fusion-711-Uncensored-Heretic-NM-DAU-MTP`](https://huggingface.co/DavidAU/Qwen3.6-27B-Fable-Fusion-711-Uncensored-Heretic-NM-DAU-MTP) | OK | Safetensors | 27.8B | ~17.6 GB | 55.6 GB (Safetensors) | `false` | `apache-2.0` | 920 | 107 | 2026-11-10 |
| 8 | [`DavidAU/Qwen3.5-9B-The-Defiant-Fable-Uncensored-Heretic-NEO-IMATRIX-MAX-MTP`](https://huggingface.co/DavidAU/Qwen3.5-9B-The-Defiant-Fable-Uncensored-Heretic-NEO-IMATRIX-MAX-MTP) | OK | Safetensors | 9.65B | ~6.1 GB | 19.3 GB (Safetensors) | `false` | `apache-2.0` | 3,033 | 31 | 2026-11-09 |
| 9 | [`orcarouter/Qwen3.8-27B-Uncensored`](https://huggingface.co/orcarouter/Qwen3.8-27B-Uncensored) | OK | Safetensors | 27.8B | ~17.6 GB | 55.6 GB (Safetensors) | `auto` | `apache-2.0` | 6,378 | 577 | 2026-12-02 |
| 10 | [`JonathanColetti/Qwen3.8-27B-Uncensored`](https://huggingface.co/JonathanColetti/Qwen3.8-27B-Uncensored) | OK | Safetensors | 27.4B | ~17.3 GB | 55.6 GB (Safetensors) | `false` | `apache-2.0` | 7,170 | 143 | 2026-08-14 |
| 11 | [`dealignai/Gemma-4-31B-JANG_4M-CRACK`](https://huggingface.co/dealignai/Gemma-4-31B-JANG_4M-CRACK) | OK | JANG/MLX | 30.7B | ~19.4 GB | 22.7 GB (JANG/MLX) | `false` | `gemma` | 7,505 | 1,799 | 2026-09-08 |
| 12 | [`orcarouter/Qwen3.8-Flash-Next-Uncensored`](https://huggingface.co/orcarouter/Qwen3.8-Flash-Next-Uncensored) | OK | Safetensors | 180.0B (MoE) | ~113.9 GB | 360.0 GB (Safetensors) | `auto` | `apache-2.0` | 3,018 | 184 | 2026-12-02 |
| 13 | [`HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive) | OK | GGUF | 7.52B (E4B) | ~4.8 GB | 5.3 GB (Q4_K_M) · 8.1 GB (Q8_K_P) | `false` | `gemma` | 533,241 | 1,667 | 2026-04-06 |
| 14 | [`HauhauCS/Qwen3.5-35B-A3B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-35B-A3B-Uncensored-HauhauCS-Aggressive) | OK | GGUF | 34.7B (A3B) | ~21.9 GB | 21.2 GB (Q4_K_M) · 36.9 GB (Q8_0) | `false` | `apache-2.0` | 108,850 | 1,537 | 2026-04-05 |
| 15 | [`dphn/dolphin-2.5-mixtral-8x7b`](https://huggingface.co/dphn/dolphin-2.5-mixtral-8x7b) | OK | Safetensors | 46.7B (8x7B MoE) | ~29.5 GB | 93.4 GB (Safetensors) | `false` | `apache-2.0` | 1,545 | 1,259 | 2024-05-21 |
| 16 | [`SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF`](https://huggingface.co/SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF) | OK | GGUF | 176.9B (MoE) | ~111.9 GB | 66.8 GB (Q2_0 min) | `false` | `apache-2.0` | 3,814,735 | 1,056 | 2026-10-24 |
| 17 | [`AtomicChat/Inkling-2-Mini-Uncensored-GGUF`](https://huggingface.co/AtomicChat/Inkling-2-Mini-Uncensored-GGUF) | OK | GGUF | 26.1B (MoE) | ~16.5 GB | 16.5 GB (AD-Q4_K) · 27.8 GB (Q8_0) | `false` | `apache-2.0` | 2,283,842 | 1,296 | 2026-11-29 |
| 18 | [`Jiunsong/supergemma4-26b-uncensored-gguf-v2`](https://huggingface.co/Jiunsong/supergemma4-26b-uncensored-gguf-v2) | OK | GGUF | 25.2B (A4B) | ~16.0 GB | 16.8 GB (Q4_K_M) | `false` | `gemma` | 24,421 | 1,013 | 2026-04-12 |
| 19 | [`0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored`](https://huggingface.co/0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored) | OK | Safetensors | 26.9B | ~17.0 GB | 53.8 GB (Safetensors) | `false` | `apache-2.0` | 5,179 | 10 | 2026-09-20 |
| 20 | [`dealignai/DeepSeek-V4.1-Flash-1017-UNCENSORED-FP8`](https://huggingface.co/dealignai/DeepSeek-V4.1-Flash-1017-UNCENSORED-FP8) | OK | FP8 | 763.2B (MoE) | ~482.7 GB | 510.3 GB (FP8) | `false` | `mit` | 9,479 | 774 | 2026-10-18 |
| 21 | [`HauhauCS/Qwen3.5-4B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-4B-Uncensored-HauhauCS-Aggressive) | OK | GGUF | 4.21B | ~2.7 GB | 2.7 GB (Q4_K_M) · 4.5 GB (Q8_0) | `false` | `apache-2.0` | 404,732 | 908 | 2026-04-05 |
| 22 | [`dealignai/GLM-5.3-CYBERSECURITY-FP8`](https://huggingface.co/dealignai/GLM-5.3-CYBERSECURITY-FP8) | OK | FP8 | 753.3B (MoE) | ~476.5 GB | 755.6 GB (FP8) | `false` | `mit` | 86,552 | 864 | 2026-09-08 |
| 23 | [`dealignai/DeepSeek-V4.1-Flash-UNCENSORED-FP8`](https://huggingface.co/dealignai/DeepSeek-V4.1-Flash-UNCENSORED-FP8) | OK | FP8 | 763.2B (MoE) | ~482.7 GB | 510.3 GB (FP8) | `false` | `mit` | 11,260 | 840 | 2026-09-11 |
| 24 | [`DavidAU/Qwen3.6-40B-Claude-4.6-Opus-Deckard-Heretic-Uncensored-Thinking`](https://huggingface.co/DavidAU/Qwen3.6-40B-Claude-4.6-Opus-Deckard-Heretic-Uncensored-Thinking) | OK | Safetensors | 39.5B | ~25.0 GB | 79.1 GB (Safetensors) | `false` | `apache-2.0` | 973 | 152 | 2026-11-09 |
| 25 | [`dphn/Dolphin-Mistral-24B-Venice-Edition`](https://huggingface.co/dphn/Dolphin-Mistral-24B-Venice-Edition) | OK | Safetensors | 24.0B | ~15.2 GB | 48.0 GB (Safetensors) | `false` | `apache-2.0` | 5,770 | 826 | 2026-06-12 |
| 26 | [`llmfan46/Qwen3-VL-32B-Instruct-ultra-uncensored-heretic`](https://huggingface.co/llmfan46/Qwen3-VL-32B-Instruct-ultra-uncensored-heretic) | OK | Safetensors | 33.4B | ~21.1 GB | 66.7 GB (Safetensors) | `false` | `apache-2.0` | 1,128 | 43 | 2026-11-19 |
| 27 | [`AtomicChat/DeepSeek-V4.1-Flash-1017-Uncensored-GSQ-RCO-GGUF`](https://huggingface.co/AtomicChat/DeepSeek-V4.1-Flash-1017-Uncensored-GSQ-RCO-GGUF) | OK | GGUF | 551.9B (MoE) | ~349.1 GB | 120.7 GB (IQ1_M min) | `false` | `mit` | 208,163 | 633 | 2026-10-31 |
| 28 | [`HauhauCS/Qwen3.6-27B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.6-27B-Uncensored-HauhauCS-Aggressive) | OK | GGUF | 26.9B | ~17.0 GB | 17.5 GB (Q4_K_P) · 32.0 GB (Q8_K_P) | `false` | `apache-2.0` | 60,059 | 758 | 2026-04-24 |
| 29 | [`DavidAU/Llama-3.2-8X3B-MOE-Dark-Champion-Instruct-uncensored-abliterated-18.4B-GGUF`](https://huggingface.co/DavidAU/Llama-3.2-8X3B-MOE-Dark-Champion-Instruct-uncensored-abliterated-18.4B-GGUF) | OK | GGUF | 18.4B (8x3B MoE) | ~11.6 GB | 11.3 GB (Q4_K_M) · 19.6 GB (Q8_0) | `false` | `apache-2.0` | 54,664 | 694 | 2026-11-09 |
| 30 | [`QuixiAI/WizardLM-13B-Uncensored`](https://huggingface.co/QuixiAI/WizardLM-13B-Uncensored) | OK | PyTorch (.bin) | 13.0B | ~8.2 GB | 26.0 GB (.bin) | `false` | `other` | 666 | 680 | 2023-05-12 |
| 31 | [`HauhauCS/Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced`](https://huggingface.co/HauhauCS/Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced) | OK | GGUF | 11.9B | ~7.5 GB | 7.4 GB (Q4_K_M) | `false` | `gemma` | 861,851 | 636 | 2026-06-25 |
| 32 | [`QuixiAI/Wizard-Vicuna-30B-Uncensored`](https://huggingface.co/QuixiAI/Wizard-Vicuna-30B-Uncensored) | OK | PyTorch (.bin) | 32.5B | ~20.6 GB | 130.1 GB (.bin) | `false` | `other` | 624 | 165 | 2024-05-20 |
| 33 | [`audnai/penclaw-GLM-5.3-abliterated`](https://huggingface.co/audnai/penclaw-GLM-5.3-abliterated) | OK | Safetensors | 753.3B (MoE) | ~476.5 GB | 1506.7 GB (Safetensors) | `manual` | `other` | 1,866 | 591 | 2026-09-02 |
| 34 | [`orcarouter/DeepSeek-V4.1-Flash-1017-abliterated-GGUF`](https://huggingface.co/orcarouter/DeepSeek-V4.1-Flash-1017-abliterated-GGUF) | OK | GGUF | 748.5B (MoE) | ~473.4 GB | 224.6 GB (Mix-128G min) | `auto` | `mit` | 208,568 | 536 | 2026-12-02 |
| 35 | [`NousResearch/Hermes-3-Llama-3.1-8B`](https://huggingface.co/NousResearch/Hermes-3-Llama-3.1-8B) | OK | Safetensors | 8.03B | ~5.1 GB | 16.1 GB (Safetensors) | `false` | `llama3` | 325,164 | 553 | 2024-09-08 |
| 36 | [`dphn/dolphin-2.9-llama3-8b`](https://huggingface.co/dphn/dolphin-2.9-llama3-8b) | OK | Safetensors | 8.03B | ~5.1 GB | 16.1 GB (Safetensors) | `false` | `llama3` | 2,675 | 530 | 2026-11-21 |
| 37 | [`QuixiAI/WizardLM-7B-Uncensored`](https://huggingface.co/QuixiAI/WizardLM-7B-Uncensored) | OK | PyTorch (.bin) | 6.74B | ~4.3 GB | 13.5 GB (.bin) | `false` | `other` | 729 | 526 | 2024-01-30 |
| 38 | [`NousResearch/Hermes-2-Pro-Mistral-7B`](https://huggingface.co/NousResearch/Hermes-2-Pro-Mistral-7B) | OK | Safetensors | 7.24B | ~4.6 GB | 14.5 GB (Safetensors) | `false` | `apache-2.0` | 2,861 | 511 | 2024-09-08 |
| 39 | [`huihui-ai/Huihui-GLM-5.3-Flash-abliterated-GGUF`](https://huggingface.co/huihui-ai/Huihui-GLM-5.3-Flash-abliterated-GGUF) | OK | GGUF | 320.8B (MoE) | ~202.9 GB | 199.7 GB (UD-Q4_K_XL) | `false` | `mit` | 185,508 | 486 | 2026-10-09 |
| 40 | [`orcarouter/Inkling-2-Mini-abliterated`](https://huggingface.co/orcarouter/Inkling-2-Mini-abliterated) | OK | Safetensors | 26.4B (MoE) | ~16.7 GB | 53.5 GB (Safetensors) | `auto` | `apache-2.0` | 847 | 39 | 2026-12-02 |
| 41 | [`NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO`](https://huggingface.co/NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO) | OK | Safetensors | 46.7B (8x7B MoE) | ~29.5 GB | 93.4 GB (Safetensors) | `false` | `apache-2.0` | 20,952 | 463 | 2024-04-30 |
| 42 | [`OpenUncensored/Inkling-2-Mini-Uncensored`](https://huggingface.co/OpenUncensored/Inkling-2-Mini-Uncensored) | OK | FP8 | 26.4B (MoE) | ~16.7 GB | 20.2 GB (FP8) | `false` | `apache-2.0` | 7,942 | 219 | 2026-11-21 |
| 43 | [`NousResearch/Hermes-2-Pro-Llama-3-8B`](https://huggingface.co/NousResearch/Hermes-2-Pro-Llama-3-8B) | OK | Safetensors | 8.03B | ~5.1 GB | 16.1 GB (Safetensors) | `false` | `llama3` | 3,509 | 460 | 2024-09-14 |
| 44 | [`NousResearch/Nous-Hermes-13b`](https://huggingface.co/NousResearch/Nous-Hermes-13b) | OK | PyTorch (.bin) | 13.0B | ~8.2 GB | 26.0 GB (.bin) | `false` | `gpl` | 829 | 455 | 2023-06-05 |
| 45 | [`DavidAU/Qwen3.6-27B-Heretic-Uncensored-FINETUNE-NEO-CODE-Di-IMatrix-MAX-GGUF`](https://huggingface.co/DavidAU/Qwen3.6-27B-Heretic-Uncensored-FINETUNE-NEO-CODE-Di-IMatrix-MAX-GGUF) | OK | GGUF | 26.9B | ~17.0 GB | 16.9 GB (Q4_K_M) · 29.9 GB (Q8_0) | `false` | `apache-2.0` | 25,032 | 438 | 2026-11-09 |
| 46 | [`dphn/Dolphin3.0-Llama3.1-8B`](https://huggingface.co/dphn/Dolphin3.0-Llama3.1-8B) | OK | Safetensors | 8.03B | ~5.1 GB | 16.1 GB (Safetensors) | `false` | `llama3.1` | 3,857 | 430 | 2026-11-21 |
| 47 | [`huihui-ai/Huihui-Qwen3.5-35B-A3B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-35B-A3B-abliterated) | OK | Safetensors | 36.0B (A3B) | ~22.7 GB | 71.9 GB (Safetensors) | `false` | `apache-2.0` | 1,293 | 422 | 2026-03-02 |
| 48 | [`georgesung/llama2_7b_chat_uncensored`](https://huggingface.co/georgesung/llama2_7b_chat_uncensored) | OK | Safetensors | 6.74B | ~4.3 GB | 26.9 GB (Safetensors) | `false` | `other` | 843 | 418 | 2026-06-22 |
| 49 | [`HauhauCS/Gemma4-26B-A4B-QAT-Uncensored-HauhauCS-Balanced-MTP`](https://huggingface.co/HauhauCS/Gemma4-26B-A4B-QAT-Uncensored-HauhauCS-Balanced-MTP) | OK | GGUF | 25.2B (A4B) | ~16.0 GB | 16.8 GB (Q4_K_M) | `false` | `gemma` | 470,030 | 403 | 2026-06-25 |
| 50 | [`HauhauCS/Gemma-4-E2B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Gemma-4-E2B-Uncensored-HauhauCS-Aggressive) | OK | GGUF | 4.65B (E2B) | ~2.9 GB | 3.5 GB (Q4_K_P) · 5.0 GB (Q8_K_P) | `false` | `gemma` | 136,560 | 400 | 2026-04-06 |
| 51 | [`localgstar/Qwen3.5-9B-Uncensored`](https://huggingface.co/localgstar/Qwen3.5-9B-Uncensored) | OK | GGUF | 8.95B | ~5.7 GB | 5.6 GB (Q4_K_M) · 9.5 GB (Q8_0) | `false` | `apache-2.0` | 787 | 4 | 2026-04-04 |
| 52 | [`OS-Software/LFM2.5-24B-A2B-Uncensored-Heretic-GGUF`](https://huggingface.co/OS-Software/LFM2.5-24B-A2B-Uncensored-Heretic-GGUF) | OK | GGUF | 24.0B (A2B) | ~15.2 GB | 14.5 GB (Q4_K_M) · 25.5 GB (Q8_0) | `false` | `other` | 3,630 | 5 | 2026-10-16 |
| 53 | [`mradermacher/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-GGUF`](https://huggingface.co/mradermacher/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-GGUF) | OK | GGUF | 9.2B | ~5.8 GB | 5.8 GB (Q4_K_M) · 9.8 GB (Q8_0) | `false` | `apache-2.0` | 1,486,024 | 296 | 2026-11-12 |
| 54 | [`llmfan46/Gemma-4-Garnet-V2-31B-it-ultra-uncensored-heretic-GGUF`](https://huggingface.co/llmfan46/Gemma-4-Garnet-V2-31B-it-ultra-uncensored-heretic-GGUF) | OK | GGUF | 30.7B | ~19.4 GB | 18.7 GB (Q4_K_M) · 32.6 GB (Q8_0) | `false` | `apache-2.0` | 9,525 | 18 | 2026-11-19 |
<!-- END:AUDIT_TABLE -->
