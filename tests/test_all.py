"""
Zero-Dependency Unittest Verification Suite for MRM-WebBench v1.0 & mrm-inspect.
Run with: python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestMrmWebBench(unittest.TestCase):
    def test_inspector_core_and_chrome_extension_parity(self) -> None:
        lib_core = (ROOT / "lib" / "inspector-core.mjs").read_text(encoding="utf-8")
        ext_core = (ROOT / "chrome-extension" / "inspector-core.mjs").read_text(encoding="utf-8")
        self.assertEqual(lib_core, ext_core)

        manifest = json.loads((ROOT / "chrome-extension" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["manifest_version"], 3)
        self.assertEqual(set(manifest["permissions"]), {"activeTab", "scripting"})
        self.assertEqual(manifest["homepage_url"], "https://kurzemnek.ru/method")
        for sz in ("16", "32", "48", "128"):
            icon_file = ROOT / "chrome-extension" / manifest["icons"][sz]
            self.assertTrue(icon_file.is_file() and icon_file.stat().st_size > 80)

    def test_server_crawler_telemetry_invariants(self) -> None:
        data = json.loads((ROOT / "results" / "server_crawler_telemetry.json").read_text(encoding="utf-8"))
        ct = data["combined_totals"]
        kz = data["origins"]["kurzemnek.ru"]
        zc = data["origins"]["ya.zerocoder.ru"]

        self.assertEqual(kz["parsed_requests"] + zc["parsed_requests"], ct["total_parsed_frozen_requests"])
        self.assertEqual(ct["total_parsed_frozen_requests"], 1155565)
        self.assertEqual(
            kz["summary_ai_crawlers"]["ai_requests_all"] + zc["summary_ai_crawlers"]["ai_requests_all"],
            345379,
        )
        self.assertEqual(ct["declared_ai_markdown_mirror_requests"], 13143)
        self.assertEqual(ct["declared_ai_llms_txt_plus_full_requests"], 45)
        self.assertEqual(round(13143 / 45, 2), ct["markdown_vs_llms_txt_ai_multiplier"])
        self.assertEqual(sum(r["combined_requests"] for r in data["ai_crawler_family_breakdown"]), 345379)

    def test_three_domain_field_study_invariants(self) -> None:
        fs = json.loads((ROOT / "results" / "three_domain_field_study.json").read_text(encoding="utf-8"))
        ec = fs["ecosystem_llm_referral_totals_2026_ytd"]
        self.assertEqual(
            ec["zerocoder_ru_llm_visits"]
            + ec["ya_zerocoder_ru_llm_visits"]
            + ec["kurzemnek_ru_consent_gated_llm_visits"],
            3985,
        )
        prom = fs["prometheus_v4_organic_trajectory_ya_zerocoder_ru"]
        self.assertEqual(prom["june_to_august_lift_pct"], 20.41)
        self.assertEqual(prom["june_to_october_lift_pct"], 146.93)

    def test_benchmark_summary_and_transcripts(self) -> None:
        summary = json.loads((ROOT / "results" / "mrm_webbench_summary.json").read_text(encoding="utf-8"))
        rows = [
            json.loads(l)
            for l in (ROOT / "results" / "blind_transcripts.jsonl").read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        self.assertEqual(len(rows), 240)
        self.assertEqual(summary["total_scenarios"], 60)
        self.assertEqual(summary["total_blind_evaluations"], 240)
        # Ensure Clean SSR HTML (W1) is realistically larger in tokens than MRM Dual-Surface (W3)
        w1_tok = summary["conditions"]["W1_Clean_SSR_HTML"]["mean_est_prompt_tokens"]
        w3_tok = summary["conditions"]["W3_MRM_v2_Dual_Surface"]["mean_est_prompt_tokens"]
        self.assertGreater(w1_tok, w3_tok * 5.0)

        for ck, c_stats in summary["conditions"].items():
            sub = [r for r in rows if r["condition"] == ck]
            self.assertEqual(len(sub), 60)
            self.assertEqual(sum(1 for r in sub if r["pass_all4"]), c_stats["pass_all4_count"])
            self.assertEqual(sum(r["correct_fields"] for r in sub), c_stats["atomic_fields_correct"])
            self.assertEqual(
                c_stats["pass_all4_count"]
                + c_stats["misattribution_scenarios"]
                + c_stats["starvation_abstention_scenarios"],
                60,
            )

    def test_zero_confidentiality_or_ip_leaks(self) -> None:
        forbidden = re.compile(
            r"getcourse|геткурс|176\.53\.229\.79|176\.53\.253\.248|y0__wgBE|/home/pulsius|/mnt/i/|getbb\.app",
            re.I,
        )
        for p in ROOT.rglob("*"):
            if not p.is_file():
                continue
            if any(part in p.parts for part in (".git", "node_modules", "__pycache__", ".pytest_cache")):
                continue
            if p.suffix.lower() in (".png", ".zip", ".pdf") or p.name == "test_all.py":
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
            m = forbidden.search(txt)
            self.assertIsNone(m, f"Forbidden token leaked in {p.relative_to(ROOT)}")


if __name__ == "__main__":
    unittest.main()
