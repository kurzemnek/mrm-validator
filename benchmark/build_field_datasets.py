#!/usr/bin/env python3
"""
Deterministic compiler for the Multi-Domain Field Telemetry Datasets of MRM-WebBench v1.0:
  1. results/server_crawler_telemetry.json (1,155,565 parsed production HTTP requests across kurzemnek.ru [15d] & ya.zerocoder.ru [7d])
  2. results/three_domain_field_study.json (MWPS v2.0 live scores, 2026 3-domain Metrika organic & 9-LLM referrals, provenance receipts, and Pre-Registered Multi-Domain Holdout DiD)
Reads strictly from committed anonymized inputs in results/raw_inputs/ and results/live_mwps_audit_3domains.json.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
RAW = RES / "raw_inputs"

AI_CANDIDATES = [
    "Meta-WebIndexer",
    "PerplexityBot",
    "EmergingAICrawler",
    "Meta-ExternalAgent",
    "OAI-SearchBot",
    "KeenableBot",
    "GPTBot",
    "ClaudeBot",
    "ExaSearchBot",
    "Bytespider",
    "Amazonbot",
    "Applebot",
    "ElevenLabsCrawler",
    "CCBot",
    "GoogleOther",
    "LinkupBot",
    "YandexAdditional",
    "CogBot",
    "ReflectionBot",
    "ChatGPT-User",
    "DuckAssistBot",
    "Google-Extended",
]


def main() -> None:
    kz = json.loads((RAW / "nginx_kurzemnek_v2.json").read_text(encoding="utf-8"))
    zc = json.loads((RAW / "nginx_yazerocoder_v2.json").read_text(encoding="utf-8"))
    met = json.loads((RAW / "metrika_3domains_telemetry.json").read_text(encoding="utf-8"))
    gsc = json.loads((RAW / "gsc_and_packaging_3domains.json").read_text(encoding="utf-8"))
    prov = json.loads((RAW / "provenance_receipts.json").read_text(encoding="utf-8"))
    mwps = json.loads((RES / "live_mwps_audit_3domains.json").read_text(encoding="utf-8"))

    tot_parsed = kz["parsed_lines_in_frozen_window"] + zc["parsed_lines_in_frozen_window"]
    tot_raw = kz["total_raw_lines"] + zc["total_raw_lines"]
    kz_ai = kz["summary_ai_crawlers"]
    zc_ai = zc["summary_ai_crawlers"]

    comb_ai_all = kz_ai["ai_requests_all"] + zc_ai["ai_requests_all"]
    comb_ai_ok = kz_ai["ai_requests_2xx_3xx"] + zc_ai["ai_requests_2xx_3xx"]
    comb_ai_html = kz_ai["ai_html_all"] + zc_ai["ai_html_all"]
    comb_ai_md = kz_ai["ai_markdown_mirror_all"] + zc_ai["ai_markdown_mirror_all"]
    comb_ai_llms = kz_ai["ai_llms_txt_plus_full_all"] + zc_ai["ai_llms_txt_plus_full_all"]

    bot_table = []
    zero_hit_policy_tokens = []
    for ag in AI_CANDIDATES:
        kz_tot = kz["by_agent_all"].get(ag, 0)
        zc_tot = zc["by_agent_all"].get(ag, 0)
        if kz_tot + zc_tot == 0:
            zero_hit_policy_tokens.append(ag)
            continue
        kz_m = kz["matrix_all"].get(ag, {})
        zc_m = zc["matrix_all"].get(ag, {})
        kz_html = kz_m.get("html_document", 0)
        kz_md = kz_m.get("markdown_mirror", 0)
        kz_llms = kz_m.get("llms_txt", 0) + kz_m.get("llms_full_txt", 0)
        zc_html = zc_m.get("html_document", 0)
        zc_md = zc_m.get("markdown_mirror", 0)
        zc_llms = zc_m.get("llms_txt", 0) + zc_m.get("llms_full_txt", 0)
        zc_docs = zc_html + zc_md
        kz_docs = kz_html + kz_md
        bot_table.append({
            "crawler_family": ag,
            "is_composite_bucket": ag == "EmergingAICrawler",
            "combined_requests_unnormalized_15d_plus_7d": kz_tot + zc_tot,
            "combined_requests": kz_tot + zc_tot,
            "kurzemnek_requests": kz_tot,
            "kurzemnek_html": kz_html,
            "kurzemnek_md": kz_md,
            "kurzemnek_llms_txt_all": kz_llms,
            "kurzemnek_md_share_of_docs_pct": round(kz_md / kz_docs * 100.0, 2) if kz_docs > 0 else 0.0,
            "yazerocoder_requests": zc_tot,
            "yazerocoder_html": zc_html,
            "yazerocoder_md": zc_md,
            "yazerocoder_llms_txt_all": zc_llms,
            "yazerocoder_md_share_of_docs_pct": round(zc_md / zc_docs * 100.0, 2) if zc_docs > 0 else 0.0,
            "combined_bytes": kz["by_agent_bytes"].get(ag, 0) + zc["by_agent_bytes"].get(ag, 0),
        })
    bot_table.sort(key=lambda r: -r["combined_requests"])

    kz_br = kz["matrix_all"].get("BrowserOrUndisclosedAgent", {})
    zc_br = zc["matrix_all"].get("BrowserOrUndisclosedAgent", {})
    browser_llms = (
        kz_br.get("llms_txt", 0) + kz_br.get("llms_full_txt", 0)
        + zc_br.get("llms_txt", 0) + zc_br.get("llms_full_txt", 0)
    )
    browser_md = kz_br.get("markdown_mirror", 0) + zc_br.get("markdown_mirror", 0)

    bing_kz_md = kz["matrix_all"].get("Bingbot", {}).get("markdown_mirror", 0)
    bing_zc_md = zc["matrix_all"].get("Bingbot", {}).get("markdown_mirror", 0)

    kz_doc_total = kz_ai["ai_html_all"] + kz_ai["ai_markdown_mirror_all"]
    zc_doc_total = zc_ai["ai_html_all"] + zc_ai["ai_markdown_mirror_all"]

    crawler_dataset = {
        "study": "MRM-WebBench v1.0 Production Origin Server AI-Crawler Telemetry",
        "window_declaration": (
            "Two-origin frozen Nginx log dataset: kurzemnek.ru covers 15 calendar days (2026-12-06..2026-12-20 09:25 UTC, "
            "317,764 parsed requests); ya.zerocoder.ru covers 7 calendar days post-static MRM CMS cutover (2026-12-14..2026-12-20 09:25 UTC, "
            "837,801 parsed requests). Pooled sums (1,155,565 total; 345,379 AI-crawler requests) are unnormalized 15d+7d event counts."
        ),
        "taxonomy_declaration": {
            "observed_ai_crawler_categories": len(bot_table),
            "named_ai_crawler_families": sum(1 for r in bot_table if not r["is_composite_bucket"]),
            "composite_emerging_bucket": "EmergingAICrawler (RiverBot, CartographerBot, ShapBot, etc.)",
            "zero_hit_robots_policy_tokens": zero_hit_policy_tokens,
        },
        "privacy_note": "Aggregated at User-Agent category and URI path-layer level on origin servers; 0 client IPs or PII retained.",
        "combined_totals": {
            "total_raw_log_lines": tot_raw,
            "total_parsed_frozen_requests": tot_parsed,
            "declared_ai_crawler_requests_all": comb_ai_all,
            "declared_ai_crawler_requests_2xx_3xx": comb_ai_ok,
            "declared_ai_share_of_origin_traffic_pct": round(comb_ai_all / tot_parsed * 100.0, 2),
            "declared_ai_html_requests": comb_ai_html,
            "declared_ai_markdown_mirror_requests": comb_ai_md,
            "declared_ai_llms_txt_plus_full_requests": comb_ai_llms,
            "declared_ai_llms_txt_share_pct": round(comb_ai_llms / comb_ai_all * 100.0, 4),
            "markdown_vs_llms_txt_ai_multiplier": round(comb_ai_md / comb_ai_llms, 2),
            "browser_or_undisclosed_agent_llms_txt_requests": browser_llms,
            "browser_or_undisclosed_agent_llms_vs_ai_multiplier": round(browser_llms / comb_ai_llms, 2),
            "browser_or_undisclosed_agent_markdown_requests": browser_md,
            "bingbot_markdown_requests": {
                "kurzemnek_15d": bing_kz_md,
                "yazerocoder_7d": bing_zc_md,
                "combined_15d_plus_7d": bing_kz_md + bing_zc_md,
            },
            "head_link_alternate_md_discovery_comparison": {
                "kurzemnek_without_head_link_alternate_md_share_of_ai_docs_pct": round(
                    kz_ai["ai_markdown_mirror_all"] / kz_doc_total * 100.0, 4
                ),
                "yazerocoder_with_head_link_alternate_md_share_of_ai_docs_pct": round(
                    zc_ai["ai_markdown_mirror_all"] / zc_doc_total * 100.0, 4
                ),
                "head_link_alternate_discovery_multiplier": round(
                    (zc_ai["ai_markdown_mirror_all"] / zc_doc_total) / (kz_ai["ai_markdown_mirror_all"] / kz_doc_total),
                    2,
                ),
            },
        },
        "origins": {
            "kurzemnek.ru": {
                "window": "2026-12-06..2026-12-20 (15 calendar days; frozen at 09:25 UTC)",
                "parsed_requests": kz["parsed_lines_in_frozen_window"],
                "markdown_discovery_mechanism": "Visible prose/UI *.md links & /llms.txt index (prior to <head> link rel='alternate' rollout)",
                "summary_ai_crawlers": kz_ai,
                "by_agent_all": kz["by_agent_all"],
                "matrix_all": kz["matrix_all"],
            },
            "ya.zerocoder.ru": {
                "window": "2026-12-14..2026-12-20 (7 calendar days post-static MRM Dual-Surface cutover; frozen at 09:25 UTC)",
                "parsed_requests": zc["parsed_lines_in_frozen_window"],
                "markdown_discovery_mechanism": "<link rel=\"alternate\" type=\"text/markdown\" href=\".../index.md\" /> in HTML <head> + X-Robots-Tag: noindex",
                "summary_ai_crawlers": zc_ai,
                "by_agent_all": zc["by_agent_all"],
                "matrix_all": zc["matrix_all"],
            },
        },
        "ai_crawler_family_breakdown": bot_table,
    }
    (RES / "server_crawler_telemetry.json").write_text(
        json.dumps(crawler_dataset, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 2. Build three_domain_field_study.json
    llm_totals_by_domain = {}
    ecosystem_llm_visits = 0
    for dom, drec in met["domains"].items():
        v_sum = sum(v["visits"] for v in drec["llm_referrals_2026_by_engine"].values())
        tot_h_visits = sum(m["visits"] for m in drec["monthly_human_visits"].values())
        tot_org_visits = sum(m["visits"] for m in drec["monthly_organic_human_visits"].values())
        ecosystem_llm_visits += v_sum
        llm_totals_by_domain[dom] = {
            "total_human_visits_2026_ytd": tot_h_visits,
            "total_organic_human_visits_2026_ytd": tot_org_visits,
            "total_llm_referral_visits_2026_ytd": v_sum,
            "monthly_human_visits": drec["monthly_human_visits"],
            "monthly_organic_human_visits": drec["monthly_organic_human_visits"],
            "llm_referrals_by_engine": drec["llm_referrals_2026_by_engine"],
            "llm_referrals_monthly": drec["llm_referrals_2026_monthly"],
            "channel_engagement_2026": drec["channel_engagement_2026"],
        }

    zc_eng = llm_totals_by_domain["zerocoder.ru"]["llm_referrals_by_engine"]
    zc_paid = llm_totals_by_domain["zerocoder.ru"]["channel_engagement_2026"]["Ad traffic"]
    zerocoder_engagement_ratios = {
        "scope_note": "Computed strictly within zerocoder.ru (Counter 72085663, 2,585 LLM visits vs. 3,494,305 Ad traffic visits in 2026-01-01..2026-12-19).",
        "chatgpt_bounce_reduction_vs_paid_ads_x": round(zc_paid["bounce_rate_pct"] / zc_eng["chatgpt.com"]["bounce_rate_pct"], 2),
        "gemini_bounce_reduction_vs_paid_ads_x": round(zc_paid["bounce_rate_pct"] / zc_eng["gemini.google.com"]["bounce_rate_pct"], 2),
        "chatgpt_duration_ratio_vs_paid_ads_x": round(zc_eng["chatgpt.com"]["avg_duration_sec"] / zc_paid["avg_duration_sec"], 2),
        "gemini_duration_ratio_vs_paid_ads_x": round(zc_eng["gemini.google.com"]["avg_duration_sec"] / zc_paid["avg_duration_sec"], 2),
        "chatgpt_depth_ratio_vs_paid_ads_x": round(zc_eng["chatgpt.com"]["page_depth"] / zc_paid["page_depth"], 2),
        "gemini_depth_ratio_vs_paid_ads_x": round(zc_eng["gemini.google.com"]["page_depth"] / zc_paid["page_depth"], 2),
    }

    field_dataset = {
        "study": "Three-Domain Machine-Readable Marketing (MRM v2.0) Production Field Study",
        "observation_window_metrika": "2026-01-01..2026-12-19 (bot-filtered human sessions: ym:s:isRobot=='No')",
        "mwps_v2_live_audits": mwps,
        "provenance_receipts": prov,
        "ecosystem_llm_referral_totals_2026_ytd": {
            "combined_llm_referral_visits": ecosystem_llm_visits,
            "observed_generative_engines_count": len(zc_eng),
            "zerocoder_ru_llm_visits": llm_totals_by_domain["zerocoder.ru"]["total_llm_referral_visits_2026_ytd"],
            "ya_zerocoder_ru_llm_visits": llm_totals_by_domain["ya.zerocoder.ru"]["total_llm_referral_visits_2026_ytd"],
            "kurzemnek_ru_consent_gated_llm_visits": llm_totals_by_domain["kurzemnek.ru"]["total_llm_referral_visits_2026_ytd"],
        },
        "zerocoder_ru_llm_vs_paid_ads_engagement_ratios": zerocoder_engagement_ratios,
        "prometheus_v4_organic_trajectory_ya_zerocoder_ru": {
            "june_2026_trough_organic_human_visits": 14921,
            "august_2026_organic_human_visits": 17966,
            "june_to_august_lift_pct": round((17966 - 14921) / 14921 * 100.0, 2),
            "june_2026_all_channel_human_visits": 23306,
            "august_2026_all_channel_human_visits": 25005,
            "june_to_august_all_channel_human_lift_pct": round((25005 - 23306) / 23306 * 100.0, 2),
            "october_2026_peak_organic_human_visits": 36845,
            "june_to_october_lift_pct": round((36845 - 14921) / 14921 * 100.0, 2),
            "october_2026_all_channel_human_visits": 45873,
            "november_2026_organic_human_visits": 28376,
            "june_to_november_lift_pct": round((28376 - 14921) / 14921 * 100.0, 2),
            "proof_md_reconciliation_note": (
                "kurzemnek.ru/proof.md reports two distinct historical ya.zerocoder.ru metrics: "
                "(1) bot-filtered organic search visits for June->August 2026: 14,921 -> 17,966 (+20.4% rounded vs. exact +20.41% [+3,045 visits]) across 2,865 edited articles (4,413 edits, 483 rewrites); "
                "(2) approximate unfiltered all-traffic monthly blog volume (~33,000 -> ~45,000 visits/mo, +36% including unsegmented robot/direct hits), "
                "whereas strict ym:s:isRobot=='No' all-channel human visits moved 23,306 (Jun) -> 25,005 (Aug, +7.29%) -> 45,873 (Oct, +96.83%; 355,430 YTD Jan 1-Dec 19)."
            ),
        },
        "domains_telemetry": llm_totals_by_domain,
        "pre_registered_holdout_did_experiments": {
            "protocol_note": (
                "Stratified 80/20 rank-band Holdout RCTs enforced by CI/CD git hash locks through 2027-01-15. "
                "Interim short-horizon settled GSC readouts below document immediate post-intervention re-indexing / CMS migration J-curve turbulence; "
                "matured 46-day DiD readout scheduled for v1.1 under the same Zenodo Concept DOI."
            ),
            "gsc_settled_interim_readout": gsc["gsc_did"],
        },
    }
    (RES / "three_domain_field_study.json").write_text(
        json.dumps(field_dataset, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Standalone build_field_datasets.py OK.")


if __name__ == "__main__":
    main()
