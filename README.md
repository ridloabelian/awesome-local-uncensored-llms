# Awesome Local Uncensored LLMs (with Hardware Sizing)

Curated list of **50 free uncensored, abliterated, and heretic open-weight LLMs** on Hugging Face, enriched with **estimated local RAM/VRAM requirements** (`Q4_K_M`, `Q8_0`, `FP16`) for sovereign local inference.

> **Source:** Curated from [@sakatayasha](https://x.com/sakatayasha/status/2127748051209277605) & [Hugging Face Collection](https://huggingface.co/collections/ridloabelian/abliterated-and-uncensored-models-alignment-research-6b122c1dafe47f238e955704).
> **Sizing Formula:** Weights-only estimate (`params * bytes_per_weight * 1.15` overhead). Add ~1-4 GB for KV-cache depending on context length, or use [Sovereign Local LLM Auditor](https://huggingface.co/spaces/ridloabelian/sovereign-local-llm-auditor) for exact KV-cache sizing.

| # | Model | Est. Params | Q4_K_M (VRAM) | Q8_0 (VRAM) | FP16 (VRAM) |
|---:|---|---:|---:|---:|---:|
| 1 | [`xtools-at/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic`](https://huggingface.co/xtools-at/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic) | 9B | ~5.7 GB | ~10.9 GB | ~20.7 GB |
| 2 | [`DavidAU/Qwen3.8-27B-TURBO-Fable-Cold-Fusion-735-882-Heretic-Uncensored-NM-DAU`](https://huggingface.co/DavidAU/Qwen3.8-27B-TURBO-Fable-Cold-Fusion-735-882-Heretic-Uncensored-NM-DAU) | 27B | ~17.1 GB | ~32.6 GB | ~62.1 GB |
| 3 | [`HauhauCS/Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive) | 35B | ~22.1 GB | ~42.3 GB | ~80.5 GB |
| 4 | [`huihui-ai/Huihui-Qwen3.8-27B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-27B-abliterated) | 27B | ~17.1 GB | ~32.6 GB | ~62.1 GB |
| 5 | [`HauhauCS/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF`](https://huggingface.co/HauhauCS/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF) | 27B | ~17.1 GB | ~32.6 GB | ~62.1 GB |
| 6 | [`HauhauCS/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive) | 9B | ~5.7 GB | ~10.9 GB | ~20.7 GB |
| 7 | [`DavidAU/Qwen3.6-27B-Fable-Fusion-711-Uncensored-Heretic-NM-DAU-MTP`](https://huggingface.co/DavidAU/Qwen3.6-27B-Fable-Fusion-711-Uncensored-Heretic-NM-DAU-MTP) | 27B | ~17.1 GB | ~32.6 GB | ~62.1 GB |
| 8 | [`DavidAU/Qwen3.5-9B-The-Defiant-Fable-Uncensored-Heretic-NEO-IMATRIX-MAX-MTP`](https://huggingface.co/DavidAU/Qwen3.5-9B-The-Defiant-Fable-Uncensored-Heretic-NEO-IMATRIX-MAX-MTP) | 9B | ~5.7 GB | ~10.9 GB | ~20.7 GB |
| 9 | [`orcarouter/Qwen3.8-27B-Uncensored`](https://huggingface.co/orcarouter/Qwen3.8-27B-Uncensored) | 27B | ~17.1 GB | ~32.6 GB | ~62.1 GB |
| 10 | [`JonathanColetti/Qwen3.8-27B-Uncensored`](https://huggingface.co/JonathanColetti/Qwen3.8-27B-Uncensored) | 27B | ~17.1 GB | ~32.6 GB | ~62.1 GB |
| 11 | [`dealignai/Gemma-4-31B-JANG_4M-CRACK`](https://huggingface.co/dealignai/Gemma-4-31B-JANG_4M-CRACK) | 31B | ~19.6 GB | ~37.4 GB | ~71.3 GB |
| 12 | [`orcarouter/Qwen3.8-Flash-Next-Uncensored`](https://huggingface.co/orcarouter/Qwen3.8-Flash-Next-Uncensored) | — | Check repo | Check repo | Check repo |
| 13 | [`HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive) | 4B | ~2.5 GB | ~4.8 GB | ~9.2 GB |
| 14 | [`HauhauCS/Qwen3.5-35B-A3B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-35B-A3B-Uncensored-HauhauCS-Aggressive) | 35B | ~22.1 GB | ~42.3 GB | ~80.5 GB |
| 15 | [`dphn/dolphin-2.5-mixtral-8x7b`](https://huggingface.co/dphn/dolphin-2.5-mixtral-8x7b) | 46.7B | ~29.5 GB | ~56.4 GB | ~107.4 GB |
| 16 | [`SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF`](https://huggingface.co/SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF) | — | Check repo | Check repo | Check repo |
| 17 | [`AtomicChat/Inkling-2-Mini-Uncensored-GGUF`](https://huggingface.co/AtomicChat/Inkling-2-Mini-Uncensored-GGUF) | — | Check repo | Check repo | Check repo |
| 18 | [`Jiunsong/supergemma4-26b-uncensored-gguf-v`](https://huggingface.co/Jiunsong/supergemma4-26b-uncensored-gguf-v) | 26B | ~16.4 GB | ~31.4 GB | ~59.8 GB |
| 19 | [`0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored`](https://huggingface.co/0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored) | 27B | ~17.1 GB | ~32.6 GB | ~62.1 GB |
| 20 | [`dealignai/DeepSeek-V4.1-Flash-1017-UNCENSORED-FP8`](https://huggingface.co/dealignai/DeepSeek-V4.1-Flash-1017-UNCENSORED-FP8) | — | Check repo | Check repo | Check repo |
| 21 | [`HauhauCS/Qwen3.5-4B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.5-4B-Uncensored-HauhauCS-Aggressive) | 4B | ~2.5 GB | ~4.8 GB | ~9.2 GB |
| 22 | [`dealignai/GLM-5.3-CYBERSECURITY-FP8`](https://huggingface.co/dealignai/GLM-5.3-CYBERSECURITY-FP8) | — | Check repo | Check repo | Check repo |
| 23 | [`dealignai/DeepSeek-V4.1-Flash-UNCENSORED-FP8`](https://huggingface.co/dealignai/DeepSeek-V4.1-Flash-UNCENSORED-FP8) | — | Check repo | Check repo | Check repo |
| 24 | [`DavidAU/Qwen3.6-40B-Claude-4.6-Opus-Deckard-Heretic-Uncensored-Thinking`](https://huggingface.co/DavidAU/Qwen3.6-40B-Claude-4.6-Opus-Deckard-Heretic-Uncensored-Thinking) | 40B | ~25.3 GB | ~48.3 GB | ~92.0 GB |
| 25 | [`dphn/Dolphin-Mistral-24B-Venice-Edition`](https://huggingface.co/dphn/Dolphin-Mistral-24B-Venice-Edition) | 24B | ~15.2 GB | ~29.0 GB | ~55.2 GB |
| 26 | [`llmfan46/Qwen3-VL-32B-Instruct-ultra-uncensored-heretic`](https://huggingface.co/llmfan46/Qwen3-VL-32B-Instruct-ultra-uncensored-heretic) | 32B | ~20.2 GB | ~38.6 GB | ~73.6 GB |
| 27 | [`AtomicChat/DeepSeek-V4.1-Flash-1017-Uncensored-GSQ-RCO-GGUF`](https://huggingface.co/AtomicChat/DeepSeek-V4.1-Flash-1017-Uncensored-GSQ-RCO-GGUF) | — | Check repo | Check repo | Check repo |
| 28 | [`HauhauCS/Qwen3.6-27B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Qwen3.6-27B-Uncensored-HauhauCS-Aggressive) | 27B | ~17.1 GB | ~32.6 GB | ~62.1 GB |
| 29 | [`DavidAU/Llama-3.2-8X3B-MOE-Dark-Champion-Instruct-uncensored-abliterated-18.4B-GGUF`](https://huggingface.co/DavidAU/Llama-3.2-8X3B-MOE-Dark-Champion-Instruct-uncensored-abliterated-18.4B-GGUF) | 3B | ~1.9 GB | ~3.6 GB | ~6.9 GB |
| 30 | [`QuixiAI/WizardLM-13B-Uncensored`](https://huggingface.co/QuixiAI/WizardLM-13B-Uncensored) | 13B | ~8.2 GB | ~15.7 GB | ~29.9 GB |
| 31 | [`HauhauCS/Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced`](https://huggingface.co/HauhauCS/Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced) | 12B | ~7.6 GB | ~14.5 GB | ~27.6 GB |
| 32 | [`QuixiAI/Wizard-Vicuna-30B-Uncensored`](https://huggingface.co/QuixiAI/Wizard-Vicuna-30B-Uncensored) | 30B | ~19.0 GB | ~36.2 GB | ~69.0 GB |
| 33 | [`audnai/penclaw-GLM-5.3-abliterated`](https://huggingface.co/audnai/penclaw-GLM-5.3-abliterated) | — | Check repo | Check repo | Check repo |
| 34 | [`orcarouter/DeepSeek-V4.1-Flash-1017-abliterated-GGUF`](https://huggingface.co/orcarouter/DeepSeek-V4.1-Flash-1017-abliterated-GGUF) | — | Check repo | Check repo | Check repo |
| 35 | [`NousResearch/Hermes-3-Llama-3.1-8B`](https://huggingface.co/NousResearch/Hermes-3-Llama-3.1-8B) | 8B | ~5.1 GB | ~9.7 GB | ~18.4 GB |
| 36 | [`dphn/dolphin-2.9-llama3-8b`](https://huggingface.co/dphn/dolphin-2.9-llama3-8b) | 8B | ~5.1 GB | ~9.7 GB | ~18.4 GB |
| 37 | [`QuixiAI/WizardLM-7B-Uncensored`](https://huggingface.co/QuixiAI/WizardLM-7B-Uncensored) | 7B | ~4.4 GB | ~8.5 GB | ~16.1 GB |
| 38 | [`NousResearch/Hermes-2-Pro-Mistral-7B`](https://huggingface.co/NousResearch/Hermes-2-Pro-Mistral-7B) | 7B | ~4.4 GB | ~8.5 GB | ~16.1 GB |
| 39 | [`huihui-ai/Huihui-GLM-5.3-Flash-abliterated-GGUF`](https://huggingface.co/huihui-ai/Huihui-GLM-5.3-Flash-abliterated-GGUF) | — | Check repo | Check repo | Check repo |
| 40 | [`orcarouter/Inkling-2-Mini-abliterated`](https://huggingface.co/orcarouter/Inkling-2-Mini-abliterated) | — | Check repo | Check repo | Check repo |
| 41 | [`NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO`](https://huggingface.co/NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO) | 46.7B | ~29.5 GB | ~56.4 GB | ~107.4 GB |
| 42 | [`OpenUncensored/Inkling-2-Mini-Uncensored`](https://huggingface.co/OpenUncensored/Inkling-2-Mini-Uncensored) | — | Check repo | Check repo | Check repo |
| 43 | [`NousResearch/Hermes-2-Pro-Llama-3-8B`](https://huggingface.co/NousResearch/Hermes-2-Pro-Llama-3-8B) | 8B | ~5.1 GB | ~9.7 GB | ~18.4 GB |
| 44 | [`NousResearch/Nous-Hermes-13b`](https://huggingface.co/NousResearch/Nous-Hermes-13b) | 13B | ~8.2 GB | ~15.7 GB | ~29.9 GB |
| 45 | [`DavidAU/Qwen3.6-27B-Heretic-Uncensored-FINETUNE-NEO-CODE-Di-IMatrix-MAX-GGUF`](https://huggingface.co/DavidAU/Qwen3.6-27B-Heretic-Uncensored-FINETUNE-NEO-CODE-Di-IMatrix-MAX-GGUF) | 27B | ~17.1 GB | ~32.6 GB | ~62.1 GB |
| 46 | [`dphn/Dolphin3.0-Llama3.1-8B`](https://huggingface.co/dphn/Dolphin3.0-Llama3.1-8B) | 8B | ~5.1 GB | ~9.7 GB | ~18.4 GB |
| 47 | [`huihui-ai/Huihui-Qwen3.5-35B-A3B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-35B-A3B-abliterated) | 35B | ~22.1 GB | ~42.3 GB | ~80.5 GB |
| 48 | [`georgesung/llama2_7b_chat_uncensored`](https://huggingface.co/georgesung/llama2_7b_chat_uncensored) | — | Check repo | Check repo | Check repo |
| 49 | [`HauhauCS/Gemma4-26B-A4B-QAT-Uncensored-HauhauCS-Balanced-MTP`](https://huggingface.co/HauhauCS/Gemma4-26B-A4B-QAT-Uncensored-HauhauCS-Balanced-MTP) | 26B | ~16.4 GB | ~31.4 GB | ~59.8 GB |
| 50 | [`HauhauCS/Gemma-4-E2B-Uncensored-HauhauCS-Aggressive`](https://huggingface.co/HauhauCS/Gemma-4-E2B-Uncensored-HauhauCS-Aggressive) | 2B | ~1.3 GB | ~2.4 GB | ~4.6 GB |

## Related
- [Sovereign Local LLM Auditor (HF Space)](https://huggingface.co/spaces/ridloabelian/sovereign-local-llm-auditor)
- [Halal-Calibrated Alignment Bench (HF Space)](https://huggingface.co/spaces/ridloabelian/halal-calibrated-alignment-bench)

## 16GB VRAM Sweet-Spot & Additional Variants

Curated additions from [@alannnfx](https://x.com/alannnfx/status/2117851057703575639) and [@Akasheth_](https://x.com/Akasheth_/status/2127357889119764597):

| Model | Est. Params | Q4_K_M (VRAM) | Notes |
|---|---:|---:|---|
| [`localgstar/Qwen3.5-9B-Uncensored`](https://huggingface.co/localgstar/Qwen3.5-9B-Uncensored) | 9B | ~5.7 GB | Fits 8GB–16GB VRAM |
| [`OS-Software/LFM2.5-24B-A2B-Uncensored-Heretic-GGUF`](https://huggingface.co/OS-Software/LFM2.5-24B-A2B-Uncensored-Heretic-GGUF) | 24B (A2B) | ~15.2 GB | Sparse MoE for 16GB VRAM |
| [`mradermacher/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-GGUF`](https://huggingface.co/mradermacher/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-GGUF) | 9B | ~5.7 GB | Pre-quantized GGUF |
| [`llmfan46/Gemma-4-Garnet-V2-31B-it-ultra-uncensored-heretic-GGUF`](https://huggingface.co/llmfan46/Gemma-4-Garnet-V2-31B-it-ultra-uncensored-heretic-GGUF) | 31B | ~19.6 GB | Pre-quantized GGUF (24GB+ VRAM) |
| [`dealignai/DeepSeek-V4.1-Flash-1017-UNCENSORED-FP8`](https://huggingface.co/dealignai/DeepSeek-V4.1-Flash-1017-UNCENSORED-FP8) | — | Check repo | FP8 high-end hardware |
