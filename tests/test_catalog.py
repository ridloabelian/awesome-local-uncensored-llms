#!/usr/bin/env python3
"""Unit and catalog-invariant tests for scripts/catalog.py."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import catalog  # noqa: E402


class TestSizingAndTiers(unittest.TestCase):
    def test_estimate_vram_gb_formula(self) -> None:
        self.assertEqual(catalog.estimate_vram_gb(9.0, "Q4_K_M"), 5.7)
        self.assertEqual(catalog.estimate_vram_gb(9.0, "Q8_0"), 10.9)
        self.assertEqual(catalog.estimate_vram_gb(9.0, "FP16"), 20.7)
        self.assertEqual(catalog.estimate_vram_gb(18.4, "Q4_K_M"), 11.6)
        with self.assertRaises(ValueError):
            catalog.estimate_vram_gb(9.0, "Q2_K")

    def test_classify_vram_tier_boundaries(self) -> None:
        self.assertEqual(catalog.classify_vram_tier(8.0), "<=8GB")
        self.assertEqual(catalog.classify_vram_tier(8.1), "12-16GB")
        self.assertEqual(catalog.classify_vram_tier(16.0), "12-16GB")
        self.assertEqual(catalog.classify_vram_tier(16.1), "24GB")
        self.assertEqual(catalog.classify_vram_tier(24.0), "24GB")
        self.assertEqual(catalog.classify_vram_tier(24.1), "32-48GB")
        self.assertEqual(catalog.classify_vram_tier(48.0), "32-48GB")
        self.assertEqual(catalog.classify_vram_tier(48.1), "64GB+")


class TestGgufParsing(unittest.TestCase):
    def test_excludes_auxiliary_and_research_files(self) -> None:
        siblings = [
            {"rfilename": "Model-FastMTP-32K.gguf", "size": 900_000_000},
            {"rfilename": "mmproj-Model-BF16.gguf", "size": 930_000_000},
            {"rfilename": "Model.mmproj-Q8_0.gguf", "size": 900_000_000},
            {"rfilename": "Model-mmproj-f16.gguf", "size": 900_000_000},
            {"rfilename": "mtp-Model-Q8_0.gguf", "size": 4_140_000_000},
            {"rfilename": "imatrix.gguf", "size": 1_500_000_000},
            {"rfilename": "dspark-Model-Q8_0.gguf", "size": 500_000_000},
            {"rfilename": "Model-LoRA.gguf", "size": 40_000_000},
            {"rfilename": "experimental/2026-11-26/Model-AD-IQ1_S.gguf", "size": 6_960_000_000},
            {"rfilename": "research/2026-11-26/Model-AD-Q4_K.gguf", "size": 16_610_000_000},
            {"rfilename": "Model-Q4_K_P.gguf", "size": 17_920_000_000},
            {"rfilename": "Model-Q8_K_P.gguf", "size": 31_460_000_000},
        ]
        parsed = catalog.parse_gguf_quants(siblings)
        quants = [q["quant"] for q in parsed["available_quants"]]
        self.assertEqual(quants, ["Q4_K_P", "Q8_K_P"])
        self.assertEqual(parsed["actual_q4_quant"], "Q4_K_P")
        self.assertEqual(parsed["actual_q4_gb"], 17.92)
        self.assertEqual(parsed["actual_q8_quant"], "Q8_K_P")
        self.assertEqual(parsed["actual_q8_gb"], 31.46)

    def test_sums_multishard_and_prioritizes_quants(self) -> None:
        siblings = [
            {"rfilename": "UD-Q4_K_XL/Model-UD-Q4_K_XL-00001-of-00002.gguf", "lfs": {"size": 100_000_000_000}},
            {"rfilename": "UD-Q4_K_XL/Model-UD-Q4_K_XL-00002-of-00002.gguf", "lfs": {"size": 99_700_000_000}},
            {"rfilename": "UD-IQ1_M/Model-UD-IQ1_M-00001-of-00002.gguf", "lfs": {"size": 50_000_000_000}},
            {"rfilename": "UD-IQ1_M/Model-UD-IQ1_M-00002-of-00002.gguf", "lfs": {"size": 47_570_000_000}},
        ]
        parsed = catalog.parse_gguf_quants(siblings)
        self.assertEqual(parsed["actual_q4_quant"], "UD-Q4_K_XL")
        self.assertEqual(parsed["actual_q4_gb"], 199.7)
        self.assertEqual(parsed["smallest_gguf_quant"], "UD-IQ1_M")
        self.assertEqual(parsed["smallest_gguf_gb"], 97.57)

    def test_handles_dot_and_lowercase_quant_names(self) -> None:
        siblings = [
            {"rfilename": "DeepSeek-V4.Q4_K_M.gguf", "size": 5_780_000_000},
            {"rfilename": "Dark-Champion-Q4_k_m.gguf", "size": 11_310_000_000},
            {"rfilename": "Inkling-AD-Q4_K.gguf", "size": 16_530_000_000},
        ]
        self.assertEqual(catalog.extract_gguf_quant(siblings[0]["rfilename"]), "Q4_K_M")
        self.assertEqual(catalog.extract_gguf_quant(siblings[1]["rfilename"]), "Q4_K_M")
        self.assertEqual(catalog.extract_gguf_quant(siblings[2]["rfilename"]), "AD-Q4_K")


class TestNativeWeights(unittest.TestCase):
    def test_prefers_root_safetensors_over_subdirectories(self) -> None:
        siblings = [
            {"rfilename": "model-00001-of-00002.safetensors", "size": 25_000_000_000},
            {"rfilename": "model-00002-of-00002.safetensors", "size": 28_800_000_000},
            {"rfilename": "GSQ-3bit/model-00001-of-00001.safetensors", "size": 12_000_000_000},
        ]
        self.assertEqual(catalog.compute_native_weights_gb(siblings), 53.8)

    def test_picks_last_subdir_when_no_root_safetensors(self) -> None:
        siblings = [
            {"rfilename": "iter10/model-00001.safetensors", "size": 50_000_000_000},
            {"rfilename": "iter12/model-00001.safetensors", "size": 55_000_000_000},
        ]
        self.assertEqual(catalog.compute_native_weights_gb(siblings), 55.0)

    def test_bin_skips_training_args(self) -> None:
        siblings = [
            {"rfilename": "pytorch_model.bin", "size": 13_480_000_000},
            {"rfilename": "training_args.bin", "size": 5_000},
        ]
        self.assertEqual(catalog.compute_native_weights_gb(siblings), 13.48)


class TestRecommend(unittest.TestCase):
    SAMPLE = [
        {
            "rank": 1,
            "id": "org/small-gguf",
            "status": "ok",
            "params_b": 8.95,
            "active_params_label": None,
            "format": "GGUF",
            "actual_q4_quant": "Q4_K_M",
            "actual_q4_gb": 5.63,
            "actual_q8_quant": "Q8_0",
            "actual_q8_gb": 9.53,
            "est_q4_gb": 5.7,
            "est_q8_gb": 10.8,
            "est_fp16_gb": 20.6,
            "gated": False,
            "license": "apache-2.0",
            "downloads": 5000,
            "likes": 100,
        },
        {
            "rank": 2,
            "id": "org/gated-18b",
            "status": "ok",
            "params_b": 18.4,
            "active_params_label": "8x3B MoE",
            "format": "GGUF",
            "actual_q4_quant": "Q4_K_M",
            "actual_q4_gb": 11.31,
            "actual_q8_quant": "Q8_0",
            "actual_q8_gb": 19.57,
            "est_q4_gb": 11.6,
            "est_q8_gb": 22.2,
            "est_fp16_gb": 42.3,
            "gated": "auto",
            "license": "apache-2.0",
            "downloads": 2000,
            "likes": 200,
        },
        {
            "rank": 3,
            "id": "org/medium-st",
            "status": "ok",
            "params_b": 13.0,
            "active_params_label": None,
            "format": "Safetensors",
            "actual_q4_quant": None,
            "actual_q4_gb": None,
            "actual_q8_quant": None,
            "actual_q8_gb": None,
            "est_q4_gb": 8.2,
            "est_q8_gb": 15.7,
            "est_fp16_gb": 29.9,
            "gated": False,
            "license": "mit",
            "downloads": 9000,
            "likes": 50,
        },
    ]

    def test_backend_ratios_and_filters(self) -> None:
        gpu16 = catalog.recommend_models(self.SAMPLE, vram=16.0, quant="Q4_K_M", backend="gpu_vram")
        self.assertEqual(gpu16["model_budget_gb"], 13.0)
        self.assertEqual([r["id"] for r in gpu16["results"]], ["org/gated-18b", "org/medium-st", "org/small-gguf"])

        no_gated = catalog.recommend_models(self.SAMPLE, vram=16.0, fmt="GGUF", exclude_gated=True)
        self.assertEqual([r["id"] for r in no_gated["results"]], ["org/small-gguf"])

        apple24 = catalog.recommend_models(self.SAMPLE, vram=24.0, backend="apple_silicon", quant="Q8_0")
        # 24 * (2/3) = 16.0 usable -> 16.0 - 1.5 - 1.5 = 13.0 budget; small-gguf Q8_0 = 9.53 * 1.1 = 10.48
        self.assertEqual(apple24["usable_pool_gb"], 16.0)
        self.assertEqual([r["id"] for r in apple24["results"]], ["org/small-gguf"])

        cpu32 = catalog.recommend_models(self.SAMPLE, vram=32.0, backend="cpu_ram", quant="Q4_K_M")
        self.assertEqual(cpu32["usable_pool_gb"], 16.0)
        self.assertEqual(cpu32["total_matching"], 3)


class TestLiveCatalogInvariants(unittest.TestCase):
    def test_repo_catalog_and_rendered_files_are_valid_and_synced(self) -> None:
        data = catalog.load_json(ROOT_DIR / "data" / "models.json")
        readme_text = (ROOT_DIR / "README.md").read_text(encoding="utf-8")
        audit_text = (ROOT_DIR / "CATALOG_AUDIT.md").read_text(encoding="utf-8")
        csv_text = (ROOT_DIR / "data" / "models.csv").read_text(encoding="utf-8")

        errors = catalog.validate_catalog(data, readme_text, audit_text, csv_text)
        self.assertEqual(errors, [], f"Catalog validation errors: {errors}")

        by_id = {m["id"]: m for m in data["models"]}
        self.assertNotIn("Jiunsong/supergemma4-26b-uncensored-gguf-v", by_id)
        self.assertIn("Jiunsong/supergemma4-26b-uncensored-gguf-v2", by_id)
        dark = by_id["DavidAU/Llama-3.2-8X3B-MOE-Dark-Champion-Instruct-uncensored-abliterated-18.4B-GGUF"]
        self.assertEqual(dark["params_b"], 18.4)
        self.assertGreater(dark["est_q4_gb"], 10.0)


if __name__ == "__main__":
    unittest.main()
