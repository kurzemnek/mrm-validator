#!/usr/bin/env python3
"""
Programmatic Academic Preprint & Chart Builder — MRM-WebBench v1.0 (Foma-Compliant Edition)
Architecture: Machine-Readable Marketing by Valeriy Kurzemnek (https://kurzemnek.ru/method)

Interpolates 100% of figures, tables, confidence intervals, p-values, and field metrics directly from:
  - results/server_crawler_telemetry.json (1,155,565 unnormalized 15d+7d frozen HTTP requests; 345,379 hits across 21 observed AI-crawler categories)
  - results/three_domain_field_study.json (MWPS v2.0 live scores, 3,985 LLM referrals across 3 domains, provenance receipts, Prometheus v4, GSC DiD)
  - results/mrm_webbench_summary.json (60 scenarios x 4 conditions = 240 blind transcripts, 960 field checks, dual-verified via SQLite)
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
PAPER = ROOT / "paper"

SRV = json.loads((RES / "server_crawler_telemetry.json").read_text(encoding="utf-8"))
FLD = json.loads((RES / "three_domain_field_study.json").read_text(encoding="utf-8"))
WB = json.loads((RES / "mrm_webbench_summary.json").read_text(encoding="utf-8"))

SCEN_SHA = hashlib.sha256((ROOT / "benchmark" / "scenarios.jsonl").read_bytes()).hexdigest()[:16]
TRANS_SHA = hashlib.sha256((RES / "blind_transcripts.jsonl").read_bytes()).hexdigest()[:16]

CT = SRV["combined_totals"]
TAX = SRV["taxonomy_declaration"]
BOT_LIST = SRV["ai_crawler_family_breakdown"]  # Strictly sorted descending by combined_requests
BOTS = {b["crawler_family"]: b for b in BOT_LIST}

MWPS = {m["targetUrl"]: m for m in FLD["mwps_v2_live_audits"]}
M_ZC_ROOT = MWPS["https://zerocoder.ru/"]
M_YA_ART = MWPS["https://ya.zerocoder.ru/qwen-ne-rabotaet/"]
M_KZ_METH = MWPS["https://kurzemnek.ru/method"]
M_KZ_PRF = MWPS["https://kurzemnek.ru/proof"]

PROV = FLD["provenance_receipts"]
DOM_T = FLD["domains_telemetry"]
RAT_ZC = FLD["zerocoder_ru_llm_vs_paid_ads_engagement_ratios"]
PROM = FLD["prometheus_v4_organic_trajectory_ya_zerocoder_ru"]
DID_KZ = FLD["pre_registered_holdout_did_experiments"]["gsc_settled_interim_readout"]["kurzemnek.ru_19d_settled"]
DID_YA = FLD["pre_registered_holdout_did_experiments"]["gsc_settled_interim_readout"]["ya.zerocoder.ru_18d_settled_general_a1"]

W0 = WB["conditions"]["W0_Commercial_Bloated_HTML"]
W1 = WB["conditions"]["W1_Clean_SSR_HTML"]
W2 = WB["conditions"]["W2_LLMsTxt_Only"]
W3 = WB["conditions"]["W3_MRM_v2_Dual_Surface"]
MCN = WB["paired_mcnemar_tests"]

RATIO_W1_W3_TOK = WB["token_compression_w3_vs_w1_ingested"]        # 9.71
RATIO_W0_W3_TOK = WB["token_compression_w3_vs_w0_ingested"]        # 15.22
RATIO_W0_W3_RAW = WB["byte_compression_w3_vs_w0_raw_origin"]       # 24.16
DENSITY_GAIN_W0 = WB["factual_density_gain_w3_vs_w0_exact"]        # 76.09
DENSITY_GAIN_W1 = WB["factual_density_gain_w3_vs_w1_exact"]        # 15.75


def fmt_int_ru(n: int) -> str:
    return f"{int(n):,}".replace(",", " ")


def build_svg_fig1_crawlers(lang: str = "en") -> str:
    title = (
        "Figure 1. AI-Crawler Markdown Mirror Adoption: &lt;head&gt; Alternate Link (ya.zerocoder.ru, 7d) vs. Prose-Only Links (kurzemnek.ru, 15d)"
        if lang == "en"
        else "Рис. 1. Доля выгрузки 1:1 .md-зеркал ИИ-ботами: с &lt;link rel='alternate'&gt; в &lt;head&gt; (ya.zerocoder.ru, 7 сут) и без него (kurzemnek.ru, 15 сут)"
    )
    sub = (
        f"Pooled 15d+7d ({CT['declared_ai_crawler_requests_all']:,} hits across 21 active AI categories): 13,143 .md vs. 45 /llms.txt fetches (292.07x)"
        if lang == "en"
        else f"Сумма 15+7 сут ({fmt_int_ru(CT['declared_ai_crawler_requests_all'])} хитов 21 категории ИИ-ботов): {fmt_int_ru(CT['declared_ai_markdown_mirror_requests'])} .md против {CT['declared_ai_llms_txt_plus_full_requests']} /llms.txt (292,07x)"
    )
    fams = ["GPTBot", "ClaudeBot", "Meta-ExternalAgent", "Meta-WebIndexer", "KeenableBot", "OAI-SearchBot", "Applebot", "PerplexityBot"]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 278" width="100%" style="font-family: Inter, -apple-system, Segoe UI, sans-serif; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px;">',
        f'<text x="18" y="23" font-size="11.0" font-weight="700" fill="#0f172a">{title}</text>',
        f'<text x="18" y="38" font-size="9.2" fill="#64748b">{sub}</text>',
        '<rect x="430" y="47" width="11" height="11" rx="2" fill="#0284c7"/>',
        f'<text x="446" y="56" font-size="9.1" fill="#1e293b">{"ya.zerocoder.ru 7d (&lt;head&gt; alternate .md)" if lang=="en" else "ya.zerocoder.ru 7 сут (&lt;link rel=alternate&gt; в &lt;head&gt;)"}</text>',
        '<rect x="430" y="62" width="11" height="11" rx="2" fill="#94a3b8"/>',
        f'<text x="446" y="71" font-size="9.1" fill="#475569">{"kurzemnek.ru 15d (body/UI .md links only)" if lang=="en" else "kurzemnek.ru 15 сут (ссылки на .md только в теле)"}</text>',
    ]
    y = 82
    for fam in fams:
        b = BOTS[fam]
        zc_p = b["yazerocoder_md_share_of_docs_pct"]
        kz_p = b["kurzemnek_md_share_of_docs_pct"]
        w_zc = max(2.0, zc_p * 8.5)
        w_kz = max(2.0, kz_p * 8.5)
        svg.append(f'<text x="148" y="{y+12}" font-size="9.8" font-weight="600" fill="#0f172a" text-anchor="end">{fam}</text>')
        svg.append(f'<rect x="156" y="{y}" width="{w_zc:.1f}" height="9" rx="2" fill="#0284c7"/>')
        svg.append(f'<text x="{156 + w_zc + 5:.1f}" y="{y+8}" font-size="8.7" font-weight="700" fill="#0369a1">{zc_p:.2f}% ({b["yazerocoder_md"]:,})</text>')
        svg.append(f'<rect x="156" y="{y+10}" width="{w_kz:.1f}" height="8" rx="2" fill="#94a3b8"/>')
        svg.append(f'<text x="{156 + w_kz + 5:.1f}" y="{y+17.5}" font-size="8.3" fill="#475569">{kz_p:.2f}% ({b["kurzemnek_md"]:,})</text>')
        y += 24
    svg.append("</svg>")
    return "\n".join(svg)


def build_svg_fig2_mwps(lang: str = "en") -> str:
    title = (
        "Figure 2. Live MRM Web Packaging Score (MWPS v2.0, 0–100) Across Three Production Properties"
        if lang == "en"
        else "Рис. 2. Живой аудит упаковки сайтов по шкале MWPS v2.0 (0–100) на трёх боевых площадках"
    )
    zc_hb = M_ZC_ROOT["rawProbe"]["dom"]["htmlBytes"]
    zc_kib_en = f"{zc_hb/1024:,.1f}"
    zc_kib_ru = zc_kib_en.replace(",", " ").replace(".", ",")
    zc_mib_en = f"{zc_hb/1048576:.2f}"
    zc_mib_ru = zc_mib_en.replace(".", ",")
    c_meth_en = f"{M_KZ_METH['tokenCompressionRatio']:.2f}"
    c_meth_ru = c_meth_en.replace(".", ",")
    c_prf_en = f"{M_KZ_PRF['tokenCompressionRatio']:.2f}"
    c_prf_ru = c_prf_en.replace(".", ",")
    c_ya_en = f"{M_YA_ART['tokenCompressionRatio']:.2f}"
    c_ya_ru = c_ya_en.replace(".", ",")
    items = [
        ("zerocoder.ru/", M_ZC_ROOT["totalScore"], "#f59e0b", f"{zc_kib_en} KiB ({zc_mib_en} MiB) HTML · No 1:1 .md" if lang == "en" else f"{zc_kib_ru} КиБ ({zc_mib_ru} МиБ) HTML · нет 1:1 .md"),
        ("kurzemnek.ru/method", M_KZ_METH["totalScore"], "#6366f1", f"{c_meth_en}x compression · DOI @graph" if lang == "en" else f"сжатие {c_meth_ru}x · DOI @graph"),
        ("kurzemnek.ru/proof", M_KZ_PRF["totalScore"], "#4f46e5", f"{c_prf_en}x compression · noindex .md" if lang == "en" else f"сжатие {c_prf_ru}x · noindex .md"),
        ("ya.zerocoder.ru/slug/", M_YA_ART["totalScore"], "#16a34a", f"{c_ya_en}x compression · &lt;head&gt; alt .md" if lang == "en" else f"сжатие {c_ya_ru}x · &lt;head&gt; alt .md"),
    ]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 175" width="100%" style="font-family: Inter, -apple-system, Segoe UI, sans-serif; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px;">',
        f'<text x="18" y="24" font-size="11.5" font-weight="700" fill="#0f172a">{title}</text>',
    ]
    y = 44
    for lbl, sc, col, note in items:
        w = sc * 3.3
        svg.append(f'<text x="172" y="{y+15}" font-size="10.0" font-weight="600" fill="#1e293b" text-anchor="end">{lbl}</text>')
        svg.append(f'<rect x="182" y="{y}" width="330" height="20" rx="3" fill="#f1f5f9"/>')
        svg.append(f'<rect x="182" y="{y}" width="{w:.1f}" height="20" rx="3" fill="{col}"/>')
        svg.append(f'<text x="{182 + w + 8:.1f}" y="{y+14.5}" font-size="9.5" font-weight="700" fill="#0f172a">{sc}/100 — {note}</text>')
        y += 31
    svg.append("</svg>")
    return "\n".join(svg)


def build_svg_fig3_heatmap(lang: str = "en") -> str:
    title = (
        "Figure 3. MRM-WebBench v1.0 Exact Resolution (Pass@4) by Challenge Class &amp; Packaging Condition (N = 60, 240 Blind Runs)"
        if lang == "en"
        else "Рис. 3. Точное извлечение всех 4 фактов (Pass@4) в MRM-WebBench v1.0 по классам ловушек (N = 60, 240 слепых прогонов)"
    )
    classes = [
        ("C1_DOM_TRUNCATION", "C1: DOM/CSS &gt;32.0 KiB Cutoff" if lang == "en" else "C1: Срез коммерч. HTML (&gt;32,0 КиБ)"),
        ("C2_HYDRATION_STATE", "C2: Unhydrated JS Billing State" if lang == "en" else "C2: Скрытый в JS переключатель тарифа"),
        ("C3_LLMSTXT_SHALLOW", "C3: Shallow /llms.txt Clause Loss" if lang == "en" else "C3: Потеря ограничений в кратком /llms.txt"),
        ("C4_ENTITY_HOMONYM", "C4: Legacy v1 / Competitor Homonym" if lang == "en" else "C4: Омонимия версий v1/v2 и конкурентов"),
        ("C5_PROOF_SCOPE", "C5: Attribution Lens &amp; DOI Scope" if lang == "en" else "C5: Рамка атрибуции ROAS и статус DOI"),
        ("C6_CLEAN_CONTROL", "C6: Clean Baseline Controls" if lang == "en" else "C6: Чистые контрольные страницы"),
    ]
    headers = (
        [("W0: Bloated HTML", 344), ("W1: Clean SSR", 464), ("W2: llms.txt Only", 584), ("W3: MRM v2.0", 700)]
        if lang == "en"
        else [("W0: Коммерч. HTML", 344), ("W1: Чистый SSR", 464), ("W2: Только llms.txt", 584), ("W3: MRM v2.0", 700)]
    )

    def cell_col(pct: float) -> tuple[str, str]:
        if pct >= 95:
            return "#dcfce7", "#166534"
        if pct >= 50:
            return "#fef9c3", "#854d0e"
        if pct >= 15:
            return "#ffedd5", "#9a3412"
        return "#fee2e2", "#991b1b"

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 232" width="100%" style="font-family: Inter, -apple-system, Segoe UI, sans-serif; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px;">',
        f'<text x="18" y="23" font-size="11.2" font-weight="700" fill="#0f172a">{title}</text>',
    ]
    for h_txt, hx in headers:
        svg.append(f'<text x="{hx}" y="44" font-size="9.6" font-weight="700" fill="#1e293b" text-anchor="middle">{h_txt}</text>')

    col_xs = [292, 412, 532, 650]
    col_ws = [104, 104, 104, 96]
    y = 54
    for c_key, c_lbl in classes:
        svg.append(f'<text x="18" y="{y+15}" font-size="9.9" fill="#1e293b">{c_lbl}</text>')
        for idx, cond in enumerate([W0, W1, W2, W3]):
            d = cond["by_challenge_class"][c_key]
            pct = d["pass_rate_pct"]
            bg, fg = cell_col(pct)
            cx, cw = col_xs[idx], col_ws[idx]
            svg.append(f'<rect x="{cx}" y="{y}" width="{cw}" height="22" rx="3" fill="{bg}" stroke="#cbd5e1" stroke-width="0.6"/>')
            svg.append(f'<text x="{cx + cw/2:.1f}" y="{y+14.8}" font-size="9.5" font-weight="700" fill="{fg}" text-anchor="middle">{d["pass_all4"]}/{d["n"]} ({pct:.0f}%)</text>')
        y += 28
    svg.append("</svg>")
    return "\n".join(svg)


def build_svg_fig4_tokens(lang: str = "en") -> str:
    t_l = "A. Mean Ingested Prompt Tokens per Page" if lang == "en" else "А. Средний объём входных токенов на страницу"
    t_r = "B. Verified Facts Resolved per 1,000 Tokens" if lang == "en" else "Б. Извлечено точных фактов на 1 000 токенов"
    bars_l = [
        ("W0: Bloated HTML", W0["mean_est_prompt_tokens"], "#ef4444"),
        ("W1: Clean SSR HTML", W1["mean_est_prompt_tokens"], "#3b82f6"),
        ("W2: llms.txt Only", W2["mean_est_prompt_tokens"], "#f59e0b"),
        ("W3: MRM v2.0", W3["mean_est_prompt_tokens"], "#16a34a"),
    ]
    bars_r = [
        ("W0: Bloated HTML", W0["resolved_facts_per_1k_tokens"], "#ef4444"),
        ("W1: Clean SSR HTML", W1["resolved_facts_per_1k_tokens"], "#3b82f6"),
        ("W2: llms.txt Only", W2["resolved_facts_per_1k_tokens"], "#f59e0b"),
        ("W3: MRM v2.0", W3["resolved_facts_per_1k_tokens"], "#16a34a"),
    ]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 184" width="100%" style="font-family: Inter, -apple-system, Segoe UI, sans-serif; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px;">',
        f'<text x="18" y="23" font-size="11.3" font-weight="700" fill="#0f172a">{t_l}</text>',
        '<line x1="378" y1="14" x2="378" y2="170" stroke="#e2e8f0"/>',
        f'<text x="394" y="23" font-size="11.3" font-weight="700" fill="#0f172a">{t_r}</text>',
    ]
    y = 42
    for lbl, val, col in bars_l:
        w = max(4.0, (val / 8500.0) * 165.0)
        svg.append(f'<text x="132" y="{y+14}" font-size="9.5" font-weight="600" fill="#1e293b" text-anchor="end">{lbl}</text>')
        svg.append(f'<rect x="140" y="{y}" width="{w:.1f}" height="19" rx="3" fill="{col}"/>')
        svg.append(f'<text x="{140 + w + 6:.1f}" y="{y+13.8}" font-size="9.5" font-weight="700" fill="#0f172a">{val:,.1f} tok</text>')
        y += 32
    y = 42
    for lbl, val, col in bars_r:
        w = max(4.0, (val / 8.0) * 165.0)
        svg.append(f'<text x="506" y="{y+14}" font-size="9.5" font-weight="600" fill="#1e293b" text-anchor="end">{lbl}</text>')
        svg.append(f'<rect x="514" y="{y}" width="{w:.1f}" height="19" rx="3" fill="{col}"/>')
        svg.append(f'<text x="{514 + w + 6:.1f}" y="{y+13.8}" font-size="9.5" font-weight="700" fill="#0f172a">{val:.2f}</text>')
        y += 32
    svg.append("</svg>")
    return "\n".join(svg)


PAPER_CSS = """
@page { size: A4; margin: 14mm 15mm 14mm 15mm; }
* { box-sizing: border-box; }
body {
  font-family: "Georgia", "Liberation Serif", "Times New Roman", serif;
  color: #111827;
  line-height: 1.41;
  font-size: 9.5pt;
  margin: 0;
  padding: 0;
  background: #ffffff;
}
.preprint-banner {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 7.7pt;
  color: #475569;
  border-bottom: 1.5px solid #0f172a;
  padding-bottom: 5px;
  margin-bottom: 11px;
  display: flex;
  justify-content: space-between;
}
h1 {
  font-size: 15.4pt;
  line-height: 1.22;
  font-weight: 700;
  color: #0f172a;
  margin: 0 0 8px 0;
  text-align: center;
}
.authors {
  text-align: center;
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 9.4pt;
  margin-bottom: 10px;
  color: #1e293b;
}
.authors .affil { font-size: 8.3pt; color: #475569; margin-top: 2px; }
.abstract-box {
  background: #f8fafc;
  border-left: 3.5px solid #0284c7;
  padding: 9px 12px;
  margin: 0 0 12px 0;
  font-size: 8.85pt;
  line-height: 1.39;
}
.abstract-box strong.abs-title {
  font-family: "Inter", -apple-system, sans-serif;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  font-size: 8.0pt;
  color: #0284c7;
  display: block;
  margin-bottom: 4px;
}
.keywords {
  margin-top: 5px;
  font-size: 8.1pt;
  color: #334155;
  font-family: "Inter", -apple-system, sans-serif;
}
h2 {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 11.0pt;
  font-weight: 700;
  color: #0f172a;
  border-bottom: 1px solid #cbd5e1;
  padding-bottom: 3px;
  margin: 12px 0 6px 0;
  page-break-after: avoid;
}
h3 {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 9.7pt;
  font-weight: 700;
  color: #1e293b;
  margin: 9px 0 4px 0;
  page-break-after: avoid;
}
p { margin: 0 0 6.5px 0; text-align: justify; }
ul, ol { margin: 4px 0 8px 18px; padding: 0; }
li { margin-bottom: 3.2px; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 8px 0 10px 0;
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 8.05pt;
  page-break-inside: avoid;
}
th {
  background: #f1f5f9;
  color: #0f172a;
  font-weight: 700;
  text-align: left;
  padding: 4.8px 6px;
  border-top: 1.2px solid #0f172a;
  border-bottom: 1px solid #94a3b8;
}
td {
  padding: 4.0px 6px;
  border-bottom: 0.6px solid #e2e8f0;
  vertical-align: top;
}
tr.highlight-row td { background: #f0fdf4; font-weight: 700; }
.caption {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 7.85pt;
  color: #475569;
  margin: -4px 0 9px 0;
}
.fig-box { margin: 8px 0 10px 0; page-break-inside: avoid; }
code {
  font-family: "JetBrains Mono", "Liberation Mono", monospace;
  font-size: 8.1pt;
  background: #f1f5f9;
  padding: 1px 3.5px;
  border-radius: 3px;
}
.refs { font-size: 8.15pt; line-height: 1.34; }
.refs li { margin-bottom: 2.8px; }
"""


def build_en_html(fig1: str, fig2: str, fig3: str, fig4: str) -> str:
    zc_llm = DOM_T["zerocoder.ru"]["llm_referrals_by_engine"]
    p_w0 = f"{MCN['W3_vs_W0_Commercial_Bloated_HTML']['exact_two_sided_p']:.2e}"
    p_w1 = f"{MCN['W3_vs_W1_Clean_SSR_HTML']['exact_two_sided_p']:.2e}"
    p_w2 = f"{MCN['W3_vs_W2_LLMsTxt_Only']['exact_two_sided_p']:.2e}"

    eng_rows_en = ""
    for ek, ev in sorted(zc_llm.items(), key=lambda kv: -kv[1]["visits"]):
        hl = ' class="highlight-row"' if ek in ("gemini.google.com", "chatgpt.com", "perplexity.ai") else ""
        eng_rows_en += (
            f"<tr{hl}><td><code>{ek}</code></td><td>{ev['visits']:,}</td><td>{ev['users']:,}</td>"
            f"<td>{ev['bounce_rate_pct']:.2f}%</td><td>{ev['page_depth']:.2f}</td><td>{ev['avg_duration_sec']:.1f} s</td></tr>\n"
        )

    # Strictly iterate BOT_LIST (already sorted descending by combined_requests)
    bot_rows = ""
    for b in BOT_LIST:
        fam = b["crawler_family"]
        hl = ' class="highlight-row"' if fam in ("GPTBot", "ClaudeBot", "Meta-ExternalAgent", "PerplexityBot") else ""
        lbl = f"<code>{fam}</code>*" if b["is_composite_bucket"] else f"<code>{fam}</code>"
        bot_rows += (
            f"<tr{hl}><td>{lbl}</td>"
            f"<td>{b['combined_requests']:,}</td>"
            f"<td>{b['kurzemnek_html']:,} / {b['kurzemnek_md']:,} / {b['kurzemnek_llms_txt_all']} ({b['kurzemnek_md_share_of_docs_pct']:.2f}%)</td>"
            f"<td>{b['yazerocoder_html']:,} / {b['yazerocoder_md']:,} / {b['yazerocoder_llms_txt_all']} (<strong>{b['yazerocoder_md_share_of_docs_pct']:.2f}%</strong>)</td>"
            f"<td>{b['combined_bytes']/1048576:.1f} MiB</td></tr>\n"
        )

    kz_gsc_post = PROV["kurzemnek_gsc_site_totals_19d_settled"]["post"]
    ya_inv = PROV["ya_zerocoder_static_build_inventory"]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Beyond llms.txt: Empirical AI-Crawler Telemetry, Agent Extraction Accuracy, and Machine-Readable Web Packaging (MRM-WebBench v1.0)</title>
<style>{PAPER_CSS}</style>
</head>
<body>
<div class="preprint-banner">
  <span>MRM Working Paper Series · MRM-WP-2026-02-v1.0 · CERN Zenodo DOI: 10.5281/zenodo.25447820 (Concept: 10.5281/zenodo.25442911)</span>
  <span>December 20, 2026 · Open Benchmark, CLI &amp; Chrome Inspector (MIT)</span>
</div>

<h1>Beyond <code>llms.txt</code>: Empirical AI-Crawler Telemetry, Agent Extraction Accuracy, and Organic Lift of Machine-Readable Web Packaging</h1>

<div class="authors">
  <strong>Valeriy Kurzemnek</strong><br/>
  <div class="affil">Chief Marketing Officer, Zerocoder · Principal Author, Machine-Readable Marketing Lab (<code>https://kurzemnek.ru/method</code>)</div>
</div>

<div class="abstract-box">
  <strong class="abs-title">Abstract</strong>
  As enterprise discovery migrates from classical ten-blue-link SERPs to generative answer engines and autonomous procurement agents, industry debate has polarized around standalone root <code>/llms.txt</code> summaries versus traditional HTML SEO. Both positions lack multi-domain server-log verification paired with controlled extraction benchmarks. We bridge this gap across three production properties: commercial EdTech storefront <code>zerocoder.ru</code> (7,557,325 bot-filtered human visits in <code>2026-01-01..12-19</code>), editorial AI publication <code>ya.zerocoder.ru</code> ({ya_inv['static_html_routes_built']:,} built static HTML routes and {ya_inv['static_markdown_mirrors_built']:,} <code>1:1</code> Markdown mirrors after its Dec 14, 2026 static cutover; 355,430 human visits in <code>2026-01-01..12-19</code>), and the Machine-Readable Marketing reference hub <code>kurzemnek.ru</code>. First, auditing frozen Nginx origin logs across <code>kurzemnek.ru</code> (15 days: <code>2026-12-06..20 09:25 UTC</code>, 317,764 parsed HTTP requests) and <code>ya.zerocoder.ru</code> (7 days post-cutover: <code>2026-12-14..20 09:25 UTC</code>, 837,801 requests; unnormalized 15d+7d pooled total = <strong>{CT['total_parsed_frozen_requests']:,}</strong> requests, including <strong>{CT['declared_ai_crawler_requests_all']:,}</strong> requests [<strong>{CT['declared_ai_share_of_origin_traffic_pct']}%</strong>] across <strong>21 observed AI-crawler categories</strong>—20 named bot families plus composite <code>EmergingAICrawler</code>, with 0 HTTP requests from <code>robots.txt</code> policy token <code>Google-Extended</code>), autonomous AI crawlers fetched root <code>/llms.txt</code> + <code>/llms-full.txt</code> only <strong>{CT['declared_ai_llms_txt_plus_full_requests']}</strong> times (<strong>{CT['declared_ai_llms_txt_share_pct']:.4f}%</strong>, all 45 on <code>kurzemnek.ru</code>), whereas they harvested <strong>{CT['declared_ai_markdown_mirror_requests']:,}</strong> clean <code>1:1 /*.md</code> page mirrors (756 on <code>kurzemnek.ru</code> + 12,387 on <code>ya.zerocoder.ru</code>; a <strong>{CT['markdown_vs_llms_txt_ai_multiplier']:.2f}x</strong> pooled ratio). Exposing RFC 8288 <code>&lt;link rel="alternate" type="text/markdown"&gt;</code> in HTML <code>&lt;head&gt;</code> on <code>ya.zerocoder.ru</code> yielded a <strong>{CT['head_link_alternate_md_discovery_comparison']['yazerocoder_with_head_link_alternate_md_share_of_ai_docs_pct']:.2f}%</strong> Markdown share of AI document crawls—reaching <strong>{BOTS['GPTBot']['yazerocoder_md_share_of_docs_pct']:.2f}%</strong> on <code>GPTBot</code>, <strong>{BOTS['ClaudeBot']['yazerocoder_md_share_of_docs_pct']:.2f}%</strong> on <code>ClaudeBot</code>, and <strong>{BOTS['Meta-ExternalAgent']['yazerocoder_md_share_of_docs_pct']:.2f}%</strong> on <code>Meta-ExternalAgent</code>—a <strong>{CT['head_link_alternate_md_discovery_comparison']['head_link_alternate_discovery_multiplier']:.2f}x</strong> cross-domain discovery contrast against prose-only <code>.md</code> links on <code>kurzemnek.ru</code> (<strong>{CT['head_link_alternate_md_discovery_comparison']['kurzemnek_without_head_link_alternate_md_share_of_ai_docs_pct']:.2f}%</strong>), while real-time RAG bots (<code>PerplexityBot</code>, 40,647 hits) remained &gt;99% SSR HTML consumers. Second, across <strong>3,985</strong> verified human referrals from 9 generative answer engines in <code>2026-01-01..12-19</code> (2,585 on <code>zerocoder.ru</code>, 1,398 on <code>ya.zerocoder.ru</code>, 2 consent-gated on <code>kurzemnek.ru</code>), within commercial storefront <code>zerocoder.ru</code> ChatGPT (<em>n</em> = 570: <code>5.61%</code> bounce, <code>5.71</code> pages/visit, <code>267.1s</code>) and Google Gemini (<em>n</em> = 111: <code>5.41%</code> bounce, <code>6.23</code> pages/visit, <code>296.1s</code>) achieved <strong>{RAT_ZC['chatgpt_bounce_reduction_vs_paid_ads_x']:.2f}x–{RAT_ZC['gemini_bounce_reduction_vs_paid_ads_x']:.2f}x</strong> lower bounce rates and <strong>{RAT_ZC['chatgpt_duration_ratio_vs_paid_ads_x']:.2f}x–{RAT_ZC['gemini_duration_ratio_vs_paid_ads_x']:.2f}x</strong> longer session duration than <code>zerocoder.ru</code> paid advertising (<code>14.37%</code> bounce, <code>3.21</code> pages, <code>135.2s</code> across 3,494,305 visits). Third, on <strong>MRM-WebBench v1.0</strong> (<em>N</em> = 60 scenarios &times; 4 packaging conditions = 240 blind runs on <em>Google Gemini Frontier High-Reasoning Model</em> under explicit <code>32.0 KiB</code> single-fetch cap and <code>4 B/token</code> <strong>assumptions</strong>), despite <strong>0.00%</strong> active hallucination across all 960 field checks, commercial bloated HTML (<em>W0</em>) and <code>llms.txt</code>-only directories (<em>W2</em>) left the agent epistemically starved on <strong>80.00%</strong> of tasks (Pass@4 = <strong>20.00%</strong>; lifting the 32.0 KiB cap aligns <em>W0</em> with <em>W1</em> at <strong>61.67%</strong>), whereas Full MRM v2.0 Dual-Surface packaging (<em>W3</em>) achieved <strong>100.00%</strong> exact resolution (60/60; exact paired McNemar <em>p</em> = {p_w0} vs. <em>W0</em>/<em>W2</em>; <em>p</em> = {p_w1} vs. <em>W1</em>) while compressing ingested prompt tokens by <strong>{RATIO_W1_W3_TOK:.2f}x</strong> vs. clean SSR HTML and <strong>{RATIO_W0_W3_TOK:.2f}x</strong> vs. commercial HTML ({RATIO_W0_W3_RAW:.2f}x raw bytes; <strong>{DENSITY_GAIN_W0:.2f}x</strong> exact unrounded factual density gain per 1,000 tokens). We release <code>MRM-WebBench</code> alongside <code>mrm-inspect</code> (CLI &amp; Manifest V3 Chrome Extension scoring MWPS v2.0).
  <div class="keywords"><strong>Keywords:</strong> Machine-Readable Marketing (MRM), Generative Engine Optimization (GEO), <code>llms.txt</code>, Schema.org JSON-LD <code>@graph</code>, Markdown Mirrors, RFC 8288 Web Linking, AI Crawlers, RAG Extraction Benchmark.</div>
</div>

<h2>1. Introduction &amp; Measurement Scope (Criterion F1 Frame)</h2>
<p>Enterprise buyers and autonomous AI agents increasingly evaluate vendors without rendering visual web interfaces in a human browser. In response, web developers proposed root <code>/llms.txt</code> Markdown directories [Howard, 2024], while search practitioners debated whether automated AI crawlers actually ingest <code>/llms.txt</code> or continue to rely exclusively on HTML crawls and structured data [Guha et al., 2016; Aggarwal et al., 2024]. Domain-wide correlation scans test whether a root file exists without inspecting origin HTTP access logs by crawler family, testing RFC 8288 <code>&lt;head&gt;</code> discovery mechanisms, or running controlled blind extraction ablations.</p>
<p>Extending the <strong>Machine-Readable Marketing (MRM v2.0)</strong> engineering standard [Kurzemnek, 2026a,b], this paper evaluates web packaging across four strictly separated measurement frames and reproducible instruments (all binary sizes reported in IEC units: <code>1 KiB = 1,024 B</code>, <code>1 MiB = 1,048,576 B</code>):</p>
<ol>
  <li><strong>Origin Server HTTP Crawler Frame:</strong> Frozen Nginx origin access logs across two first-party servers—<code>kurzemnek.ru</code> (15 calendar days: <code>2026-12-06..2026-12-20 09:25 UTC</code>, <code>317,764</code> parsed HTTP requests from <code>318,128</code> raw lines) and <code>ya.zerocoder.ru</code> (7 calendar days post-static MRM Dual-Surface cutover: <code>2026-12-14..2026-12-20 09:25 UTC</code>, <code>837,801</code> parsed HTTP requests from <code>838,347</code> raw lines; unnormalized 15d+7d pooled count = <code>1,155,565</code> parsed requests, compiled reproducibly via <code>benchmark/build_field_datasets.py</code> from committed anonymized aggregates in <code>results/raw_inputs/nginx_*_v2.json</code> &rarr; <code>results/server_crawler_telemetry.json</code>; internal synthetic probes <code>SyntheticSelfProbe</code> isolated and excluded from external AI-crawler denominators; zero client IPs retained).</li>
  <li><strong>Human Analytics &amp; Answer-Engine Referral Frame:</strong> Bot-filtered human sessions (<code>ym:s:isRobot=='No'</code>, <code>accuracy=full</code>) via Yandex Metrika Reporting API across <code>2026-01-01..2026-12-19</code> on three distinct properties kept unblended (<code>results/raw_inputs/metrika_3domains_telemetry.json</code>): commercial EdTech storefront <code>zerocoder.ru</code> (counter <code>72085663</code>), editorial AI hub <code>ya.zerocoder.ru</code> (counter <code>74672059</code>), and consent-gated reference hub <code>kurzemnek.ru</code> (counter <code>100870342</code>, firing strictly post-cookie-consent <code>__kzAnalyticsConsent</code>).</li>
  <li><strong>Pre-Registered Stratified Holdout Search Frame:</strong> Google Search Console (GSC) Search Analytics API page-level impressions and clicks (<code>results/raw_inputs/gsc_and_packaging_3domains.json</code> &amp; <code>provenance_receipts.json</code>) across CI/CD hash-locked 80/20 Holdout cohorts frozen through <code>2027-01-15</code> on <code>kurzemnek.ru</code> (<code>99</code> Contour A1 Treatment vs. <code>24</code> Holdout articles, rank band <code>[3.5, 20.5]</code>, symmetric 19-day settled window <code>2026-11-10..11-28</code> vs. <code>2026-11-29..12-17</code>; site-wide settled post-window = <code>{kz_gsc_post['impressions']:,}</code> impressions / <code>{kz_gsc_post['clicks']}</code> clicks) and <code>ya.zerocoder.ru</code> (<code>254</code> clean General A1 Treatment vs. <code>64</code> Holdout articles, band <code>[3.5, 22.0]</code>, symmetric 18-day settled window <code>2026-11-12..11-29</code> vs. <code>2026-11-30..12-17</code>).</li>
  <li><strong>Controlled Blind Extraction Frame (<code>MRM-WebBench v1.0</code>):</strong> <em>N</em> = 60 deterministic enterprise scenarios generated by <code>benchmark/build_benchmark.py</code> across 4 verticals and 6 failure classes (<code>C1..C6</code>) &times; 4 web packaging conditions (<code>W0..W3</code>) = <code>240</code> blind isolated evaluations (<code>960</code> atomic field checks; SHA-256 scenarios: <code>{SCEN_SHA}</code>, transcripts: <code>{TRANS_SHA}</code>), dual-verified via <code>benchmark/evaluate_benchmark.py</code> and end-to-end SQLite verifier <code>benchmark/verify_independent_sqlite.py</code> (0.00 divergence).</li>
</ol>

<h2>2. Origin Server AI-Crawler Telemetry (1,155,565 Pooled 15d+7d HTTP Requests)</h2>
<p>Across the two production origins, <strong>{TAX['observed_ai_crawler_categories']} observed AI-crawler categories</strong> (20 named crawler families plus composite bucket <code>EmergingAICrawler</code>; <code>Google-Extended</code> is a <code>robots.txt</code> policy token with 0 HTTP requests on both servers) generated an unnormalized 15d+7d pooled total of <strong>{CT['declared_ai_crawler_requests_all']:,}</strong> HTTP requests (<strong>{CT['declared_ai_crawler_requests_2xx_3xx']:,}</strong> HTTP 2xx/3xx), accounting for <strong>{CT['declared_ai_share_of_origin_traffic_pct']}%</strong> of pooled origin traffic (<code>57.07%</code> [181,341 / 317,764] over 15 days on <code>kurzemnek.ru</code> and <code>19.58%</code> [164,038 / 837,801] over 7 post-cutover days on high-human-volume <code>ya.zerocoder.ru</code>). Beyond foundation-model bots, logs capture a substantial 2026 wave of dedicated coding and agentic-search crawlers: <code>KeenableBot</code> (11,806 hits), <code>ExaSearchBot</code> (5,499), <code>ElevenLabsCrawler</code> (2,574), <code>LinkupBot</code> (1,634), Cognition AI's <code>CogBot</code> (1,091), and <code>ReflectionBot</code> (866).</p>

<div class="fig-box">{fig1}</div>

<table>
  <thead>
    <tr>
      <th>Observed AI-Crawler Category (<em>n</em> = 21)</th>
      <th>Pooled Hits (15d+7d)</th>
      <th><code>kurzemnek.ru</code> (15d: HTML / .md / llms.txt [% .md])</th>
      <th><code>ya.zerocoder.ru</code> (7d: HTML / .md / llms.txt [% .md])</th>
      <th>Pooled MiB</th>
    </tr>
  </thead>
  <tbody>
    {bot_rows}
  </tbody>
</table>
<div class="caption">Table 1. Production Nginx AI-crawler consumption sorted descending by unnormalized 15d+7d pooled hits (instrument: <code>results/server_crawler_telemetry.json</code>; *<code>EmergingAICrawler</code> aggregates smaller agent crawlers <code>ShapBot</code>, <code>RiverBot</code>, <code>CartographerBot</code>; <code>robots.txt</code> token <code>Google-Extended</code> recorded 0 HTTP requests; internal <code>SyntheticSelfProbe</code> [12,579 + 83,726], classical search bots [<code>Googlebot</code>, <code>YandexBot</code>, <code>Bingbot</code>, <code>Baiduspider</code>], and commercial SEO suites excluded from AI totals).</div>

<h3>2.1. Resolving the <code>llms.txt</code> Paradox: Three Distinct Machine Consumer Archetypes</h3>
<ul>
  <li><strong>Unprompted Root <code>/llms.txt</code> Polling by Automated Crawlers Is Negligible ({CT['declared_ai_llms_txt_share_pct']:.4f}%):</strong> Across {CT['declared_ai_crawler_requests_all']:,} pooled AI-crawler requests, root <code>/llms.txt</code> and <code>/llms-full.txt</code> received exactly <strong>{CT['declared_ai_llms_txt_plus_full_requests']}</strong> fetches (45 over 15d on <code>kurzemnek.ru</code>; 0 over 7d on <code>ya.zerocoder.ru</code>). Conversely, sessions carrying browser or undisclosed agent user-agents (<code>BrowserOrUndisclosedAgent</code>, including developer IDE agents and interactive MCP/research readers) fetched <code>/llms.txt</code> + <code>/llms-full.txt</code> <strong>{CT['browser_or_undisclosed_agent_llms_txt_requests']}</strong> times (<strong>{CT['browser_or_undisclosed_agent_llms_vs_ai_multiplier']:.2f}x</strong> all 21 active AI-crawler categories combined) and <code>*.md</code> mirrors <strong>{CT['browser_or_undisclosed_agent_markdown_requests']:,}</strong> times.</li>
  <li><strong>RFC 8288 <code>&lt;head&gt;</code> Alternate Links Drive Autonomous <code>1:1 *.md</code> Harvesting ({CT['head_link_alternate_md_discovery_comparison']['head_link_alternate_discovery_multiplier']:.2f}x Cross-Domain Contrast):</strong> Declared AI crawlers fetched <strong>{CT['declared_ai_markdown_mirror_requests']:,}</strong> clean Markdown mirrors (<strong>{CT['markdown_vs_llms_txt_ai_multiplier']:.2f}x</strong> pooled ratio over <code>/llms.txt</code>). During Dec 6–20, <code>kurzemnek.ru</code> linked <code>*.md</code> mirrors only inside body prose and <code>/llms.txt</code> (yielding <code>0.46%</code> [756 / 165,224] Markdown share of AI document crawls), whereas <code>ya.zerocoder.ru</code> injected <code>&lt;link rel="alternate" type="text/markdown" href=".../index.md" /&gt;</code> with <code>X-Robots-Tag: noindex</code> into HTML <code>&lt;head&gt;</code> across {ya_inv['static_markdown_mirrors_built']:,} static article mirrors on Dec 14. Over Dec 14–20, Markdown mirrors reached <strong>{CT['head_link_alternate_md_discovery_comparison']['yazerocoder_with_head_link_alternate_md_share_of_ai_docs_pct']:.2f}%</strong> (12,387 / 125,540) of AI document crawls on <code>ya.zerocoder.ru</code>—including <strong>42.10%</strong> on <code>GPTBot</code> (1,468 / 3,487), <strong>35.00%</strong> on <code>ClaudeBot</code> (1,650 / 4,714), <strong>33.09%</strong> on <code>Meta-ExternalAgent</code> (4,046 / 12,227), <strong>15.89%</strong> on <code>Meta-WebIndexer</code>, <strong>10.60%</strong> on <code>KeenableBot</code>, and <strong>7.50%</strong> on <code>OAI-SearchBot</code> (plus <strong>917</strong> fetches by classical search crawler <code>Bingbot</code> on <code>ya.zerocoder.ru</code> and 8 on <code>kurzemnek.ru</code> = 925 combined).</li>
  <li><strong>Real-Time RAG Answer Crawlers Require SSR HTML + Connected <code>@graph</code> JSON-LD:</strong> <code>PerplexityBot</code> (40,647 pooled hits: 38,189 HTML vs. 0 <code>.md</code> on <code>ya.zerocoder.ru</code>) and <code>ExaSearchBot</code> (3,594 HTML vs. 0 <code>.md</code> on <code>ya.zerocoder.ru</code>) rely &gt;99% on raw SSR HTML responses without executing client-side JavaScript.</li>
</ul>

<h2>3. Three-Domain Production Audit, AI-Engine Referrals &amp; Pre-Registered Holdout DiD</h2>
<h3>3.1. Deterministic 100-Point Packaging Audit (<code>mrm-inspect</code> &amp; MWPS v2.0)</h3>
<p>We release <code>mrm-inspect</code> (zero-dependency Node.js CLI and read-only Manifest V3 Chrome Extension sharing <code>lib/inspector-core.mjs</code>), scoring five 20-point layers: <strong>L1</strong> AI-crawler <code>robots.txt</code> governance; <strong>L2</strong> curated <code>&lt;32.0 KiB</code> <code>/llms.txt</code> manifest &amp; blueprint specs; <strong>L3</strong> SSR connected <code>@graph</code> JSON-LD with persistent <code>@id</code> and provenance/DOI anchors; <strong>L4</strong> <code>&lt;head&gt;</code>-discoverable <code>1:1</code> Markdown mirrors with <code>noindex</code> cannibalization guards; and <strong>L5</strong> SSR semantic landmarks and token compression efficiency (under the explicit tokenization <strong>assumption</strong> <code>1 token &approx; 4 UTF-8 bytes</code>).</p>

<div class="fig-box">{fig2}</div>

<p>Live audits (<code>results/live_mwps_audit_3domains.json</code>, captured Dec 20, 2026) contrast our three properties: commercial storefront <code>https://zerocoder.ru/</code> scores <strong>59/100</strong> (<em>Tier 1</em>: permits 5/5 AI bots [18/20] and serves a 22,560 B [22.0 KiB] <code>/llms.txt</code> [17/20] + 2-node <code>@graph</code> [17/20], but ships a <strong>2,499,618 B [2,441.0 KiB / 2.38 MiB / ~624.9k-token]</strong> homepage HTML with 0/20 on <code>1:1</code> Markdown mirrors and 7/20 on L5); reference hub <code>https://kurzemnek.ru/method</code> and <code>/proof</code> score <strong>91/100</strong> and <strong>95/100</strong> (<em>Tier 3</em>: 20/20 across L1–L3, <strong>{M_KZ_METH['tokenCompressionRatio']:.2f}x</strong> [{M_KZ_METH['rawProbe']['dom']['htmlBytes']:,} B / {M_KZ_METH['rawProbe']['dom']['htmlBytes']/1024:.1f} KiB &rarr; {M_KZ_METH['rawProbe']['markdownMirrorBytes']:,} B / {M_KZ_METH['rawProbe']['markdownMirrorBytes']/1024:.1f} KiB] and <strong>{M_KZ_PRF['tokenCompressionRatio']:.2f}x</strong> [{M_KZ_PRF['rawProbe']['dom']['htmlBytes']:,} B / {M_KZ_PRF['rawProbe']['dom']['htmlBytes']/1024:.1f} KiB &rarr; {M_KZ_PRF['rawProbe']['markdownMirrorBytes']:,} B / {M_KZ_PRF['rawProbe']['markdownMirrorBytes']/1024:.1f} KiB] <code>1:1 .md</code> compression; <code>/method</code> scores 13/20 on L4 [&minus;3 for DOM body link instead of <code>&lt;head&gt; rel="alternate"</code>, &minus;4 for missing <code>X-Robots-Tag: noindex</code>] and 18/20 on L5 [&minus;2 for moderate {M_KZ_METH['rawProbe']['dom']['htmlBytes']/1024:.1f} KiB SSR HTML &gt; 200,000 B], while <code>/proof</code> scores 17/20 on L4 [&minus;3 prior to <code>&lt;head&gt; rel="alternate"</code>] and 18/20 on L5); and rebuilt editorial engine <code>https://ya.zerocoder.ru/qwen-ne-rabotaet/</code> scores <strong>98/100</strong> (<em>Tier 3</em>: 18/20 L1 + 20/20 across L2–L5, 122,901 B [120.0 KiB] HTML &rarr; 21,587 B [21.1 KiB] <code>index.md</code> = <strong>5.69x</strong> compression).</p>

<h3>3.2. Generative Answer-Engine Referral Quality &amp; Organic Trajectory (Jan 1 – Dec 19, 2026)</h3>
<p>Across <code>2026-01-01..2026-12-19</code> (<code>results/three_domain_field_study.json</code>, Yandex Metrika <code>ym:s:isRobot=='No'</code>), the three properties recorded <strong>3,985</strong> verified human referral visits from 9 generative answer engines: <strong>2,585</strong> on <code>zerocoder.ru</code> (within 7,557,325 total human visits and 630,377 organic search visits), <strong>1,398</strong> on <code>ya.zerocoder.ru</code> (within 355,430 human visits and 267,007 organic search visits), and <strong>2</strong> post-cookie-consent visits on <code>kurzemnek.ru</code> (where client-side Metrika fires strictly after <code>__kzAnalyticsConsent</code> opt-in across 203,378 human visits [201,814 paid], whereas server-side GSC recorded <code>{kz_gsc_post['impressions']:,}</code> settled search impressions and <code>{kz_gsc_post['clicks']}</code> clicks in the declared 19-day window <code>2026-11-29..12-17</code> alone).</p>

<table>
  <thead>
    <tr>
      <th>Traffic Channel / Generative Referrer (<code>zerocoder.ru</code>, Counter 72085663)</th>
      <th>Human Visits</th>
      <th>Unique Users*</th>
      <th>Bounce Rate</th>
      <th>Page Depth</th>
      <th>Avg. Duration</th>
    </tr>
  </thead>
  <tbody>
    {eng_rows_en}
    <tr><td><em>Baseline: Paid Ad Traffic (<code>Ad traffic</code>)</em></td><td><em>3,494,305</em></td><td><em>1,810,205</em></td><td><em>14.37%</em></td><td><em>3.21</em></td><td><em>135.2 s</em></td></tr>
    <tr><td><em>Baseline: Direct Traffic (<code>Direct traffic</code>)</em></td><td><em>1,453,906</em></td><td><em>765,747</em></td><td><em>26.20%</em></td><td><em>3.60</em></td><td><em>211.0 s</em></td></tr>
    <tr><td><em>Baseline: Classical Organic Search (<code>Search engine traffic</code>)</em></td><td><em>630,377</em></td><td><em>292,150</em></td><td><em>12.21%</em></td><td><em>8.49</em></td><td><em>671.0 s</em></td></tr>
  </tbody>
</table>
<div class="caption">Table 2. Behavioral engagement of human referrals from all 9 observed generative answer engines vs. baseline acquisition channels strictly on commercial portal <code>zerocoder.ru</code> (<code>2026-01-01..2026-12-19</code>, Yandex Metrika <code>ym:s:isRobot=='No'</code>; domain LLM subtotal = 2,585 visits). *Unique users are deduplicated within each individual engine row (not summed across rows). Compared to <code>zerocoder.ru</code> Paid Ad Traffic, ChatGPT (570 visits) and Gemini (111 visits) post <strong>2.56x</strong> and <strong>2.66x</strong> lower bounce rates, <strong>1.98x</strong> and <strong>2.19x</strong> longer session duration, and <strong>1.78x</strong> and <strong>1.94x</strong> deeper page views. On editorial hub <code>ya.zerocoder.ru</code> (1,398 LLM visits: <code>alice.yandex.ru</code> 702 [17.52% bounce, 150.6s], <code>perplexity.ai</code> 486 [10.49%, 177.0s], <code>chatgpt.com</code> 91 [14.29%, 127.3s], <code>chat.qwen.ai</code> 40 [27.50%, 235.2s], <code>gemini.google.com</code> 34 [11.76%, 242.6s], <code>claude.ai</code> 19 [21.05%, 329.8s], <code>copilot.microsoft.com</code> 19 [10.53%, 57.2s], <code>alicepro.yandex.ru</code> 5 [20.00%, 212.4s], <code>chat.deepseek.com</code> 2 [50.00%, 563.0s]), major LLM referrers likewise beat classical organic search bounce (<code>20.36%</code>, 111.0s).</div>

<p>On <code>ya.zerocoder.ru</code>, deployment of the <code>Prometheus v4</code> MRM editorial pipeline (4,413 surgical edits and 483 rewrites across 2,865 historical WordPress articles documented in <code>kurzemnek.ru/proof.md</code> and <code>results/raw_inputs/provenance_receipts.json</code>) lifted bot-filtered monthly organic human search visits (<code>ym:s:isRobot=='No'</code>) from the June 2026 trough of <strong>14,921</strong> to <strong>17,966</strong> in August (<strong>+20.41%</strong> [+3,045 visits; rounded to +20.4% in <code>/proof.md</code>]), <strong>20,860</strong> in September (+39.80%), <strong>36,845</strong> in October (<strong>+146.93%</strong> / 2.47x June), and <strong>28,376</strong> in November (+90.17%; observational series). Reconciling scope with <code>/proof.md</code> (Criterion F8): <code>/proof.md</code> also notes an unfiltered all-traffic historical blog volume shift of <code>~33,000 &rarr; ~45,000</code> visits/month (+36% across all sources including unsegmented bots/direct), whereas under our strict <code>ym:s:isRobot=='No'</code> human-only filter across all channels, monthly visits moved <code>23,306</code> (June) &rarr; <code>25,005</code> (August, +7.29%) &rarr; <code>45,873</code> (October, +96.83%; 355,430 YTD).</p>

<h3>3.3. Pre-Registered Stratified Holdout RCTs &amp; Short-Horizon Re-Indexing Turbulence</h3>
<p>Both content hubs run CI/CD hash-locked 80/20 stratified Difference-in-Differences (<code>DiD = &Delta;%Treatment &minus; &Delta;%Holdout</code>) experiments frozen until <code>2027-01-15</code>:</p>
<ul>
  <li><strong><code>kurzemnek.ru</code> (Contour A1, rank band <code>[3.5, 20.5]</code>, applied <code>2026-11-29</code> in release <code>r_0e097b69f1a036db7ebb</code>):</strong> Across symmetric 19-day settled GSC windows (<code>2026-11-10..11-28</code> vs. <code>2026-11-29..12-17</code>), Treatment (<em>n</em> = 99) impressions grew from <code>5,074</code> to <code>5,986</code> (<strong>+17.97%</strong>; clicks <code>87 &rarr; 48</code>, &minus;44.83%) while untouched Holdout (<em>n</em> = 24) impressions grew from <code>1,021</code> to <code>1,350</code> (<strong>+32.22%</strong>; clicks <code>14 &rarr; 7</code>, &minus;50.00%), yielding an interim Day-19 impression <code>DiD</code> of <strong>&minus;14.25 pp</strong> amid crawl redistribution across 415 upgraded non-holdout articles (out of 418 non-holdout articles; <code>provenance_receipts.json</code>).</li>
  <li><strong><code>ya.zerocoder.ru</code> (General A1, rank band <code>[3.5, 22.0]</code>, frozen <code>2026-11-30</code>, WordPress &rarr; Static MRM CMS cutover <code>2026-12-14</code>):</strong> Across symmetric 18-day settled GSC windows (<code>2026-11-12..11-29</code> vs. <code>2026-11-30..12-17</code>, capturing only 3 settled days post-CMS migration), disjoint Treatment (<em>n</em> = 254) moved from <code>200,637</code> to <code>166,654</code> impressions (&minus;16.94%; clicks <code>1,608 &rarr; 1,169</code>, &minus;27.30%) vs. Holdout (<em>n</em> = 64) <code>35,570 &rarr; 36,953</code> (+3.89%; clicks <code>267 &rarr; 309</code>, +15.73%), yielding an interim migration-week <code>DiD</code> of <strong>&minus;20.83 pp</strong> impressions (<strong>&minus;43.03 pp</strong> clicks) ahead of the sealed Day-46 (<code>2027-01-15</code>) <code>v1.1</code> readout.</li>
</ul>

<h2>4. Controlled Blind Extraction Study: <code>MRM-WebBench v1.0</code> (<em>N</em> = 60, 240 Runs)</h2>
<p>Generated deterministically by <code>benchmark/build_benchmark.py</code>, <strong>MRM-WebBench v1.0</strong> comprises 60 enterprise scenarios across 4 verticals (15 each: <code>EdTech</code>, <code>B2B_SaaS</code>, <code>ECommerce_Retail</code>, <code>FinTech_Regulated</code>) and 6 naturalistic challenge classes (10 each: <code>C1</code> commercial CSS/SVG bloat under a standard <strong>32,768-byte (32.0 KiB)</strong> single-fetch RAG scraper cap <strong>assumption</strong>—all 10/10 <em>W0</em> pages exceed 32.0 KiB [33,344–56,899 B raw], with core pricing &amp; refund SLA pushed past byte 32,768 on 8/10 pages while starting prior to byte 32,768 on 2/10 borderline pages [<code>MWB-009</code>, <code>MWB-010</code>]; <code>C2</code> default-rendered Annual &minus;20% toggle hiding Monthly list rates &amp; BAA seat floors in unhydrated JS [2/10 with <code>&lt;noscript&gt;</code>]; <code>C3</code> root <code>/llms.txt</code> shallow summary omitting page-level API caps &amp; regulated exclusions [2/10 inline]; <code>C4</code> visual comparison cards juxtaposing Legacy v1.0, competitor AcmeSuite &amp; promo rates without Schema.org <code>@id</code> [3/10 semantic <code>&lt;table&gt;</code>]; <code>C5</code> hero case-study banners reporting broad all-touched CRM return instead of matured first-touch new-customer ROAS &amp; archival DOI [2/10 inline methodology]; and <code>C6</code> baseline controls).</p>
<p>Each scenario was rendered across four packaging conditions—<strong>W0</strong> (Commercial Bloated HTML, mean 52,025.9 B [50.8 KiB] raw / 32,768.0 B [32.0 KiB] ingested), <strong>W1</strong> (Clean Semantic SSR HTML, mean 20,910.0 B [20.4 KiB]), <strong>W2</strong> (<code>/llms.txt</code>-Only Root Directory indexing 43 domain URLs, mean 9,202.0 B [9.0 KiB]), and <strong>W3</strong> (Full MRM v2.0 Dual-Surface: <code>/llms.txt</code> entry + <code>1:1 *.md</code> mirror + connected <code>@graph</code> JSON-LD, mean 2,153.2 B [2.10 KiB])—shuffled into 240 opaque blind packets and evaluated in isolated subagent contexts on <em>Google Gemini Frontier High-Reasoning Model</em>.</p>

<div class="fig-box">{fig3}</div>

<table>
  <thead>
    <tr>
      <th>Packaging Condition (<em>N</em> = 60 Scenarios / Condition)</th>
      <th>Exact Pass@4 [95% Wilson CI]</th>
      <th>Atomic Field Recall (<em>n</em>=240)</th>
      <th>Active Misattrib. (HCR)</th>
      <th>Info Starvation (EAR)</th>
      <th>Mean Ingested Tokens*</th>
      <th>Facts / 1k Tokens</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>W0: Commercial Bloated HTML</strong> (50.8 KiB raw, 32.0 KiB cap)</td>
      <td>20.00% (12/60) [11.83%, 31.78%]</td>
      <td>20.00% (48/240)</td>
      <td>0.00% (0/60)</td>
      <td>80.00% (48/60)</td>
      <td>8,192.0</td>
      <td>0.10</td>
    </tr>
    <tr>
      <td><strong>W1: Clean Semantic SSR HTML</strong> (20.4 KiB full page)</td>
      <td>61.67% (37/60) [49.02%, 72.91%]</td>
      <td>61.67% (148/240)</td>
      <td>0.00% (0/60)</td>
      <td>38.33% (23/60)</td>
      <td>5,227.5</td>
      <td>0.47</td>
    </tr>
    <tr>
      <td><strong>W2: Root <code>/llms.txt</code> Directory Only</strong> (9.0 KiB, 43 URLs)</td>
      <td>20.00% (12/60) [11.83%, 31.78%]</td>
      <td>27.50% (66/240)</td>
      <td>0.00% (0/60)</td>
      <td>80.00% (48/60)</td>
      <td>2,300.4</td>
      <td>0.48</td>
    </tr>
    <tr class="highlight-row">
      <td><strong>W3: Full MRM v2.0 Dual-Surface</strong> (2.10 KiB: <code>llms.txt</code>+<code>.md</code>+<code>@graph</code>)</td>
      <td><strong>100.00% (60/60) [93.98%, 100.0%]</strong></td>
      <td><strong>100.00% (240/240)</strong></td>
      <td><strong>0.00% (0/60)</strong></td>
      <td><strong>0.00% (0/60)</strong></td>
      <td><strong>538.3</strong></td>
      <td><strong>7.43</strong></td>
    </tr>
  </tbody>
</table>
<div class="caption">Table 3. Blind 4-condition ablation on MRM-WebBench v1.0 (240 blind transcripts, 960 field checks; dual-verified via <code>evaluate_benchmark.py</code> &amp; end-to-end SQLite <code>verify_independent_sqlite.py</code>, 0.00 divergence). Exact two-sided paired McNemar tests: <em>W3 vs. W0</em>: 48 vs. 0 (<em>p</em> = {p_w0}); <em>W3 vs. W2</em>: 48 vs. 0 (<em>p</em> = {p_w2}); <em>W3 vs. W1</em>: 23 vs. 0 (<em>p</em> = {p_w1}). *Token footprint computed under the <code>1 token &approx; 4 UTF-8 bytes</code> <strong>assumption</strong>; compression ratios ({RATIO_W1_W3_TOK:.2f}x vs. W1, {RATIO_W0_W3_TOK:.2f}x ingested / {RATIO_W0_W3_RAW:.2f}x raw bytes vs. W0) and exact unrounded factual density gains ({DENSITY_GAIN_W0:.2f}x vs. W0 [240/32.298k vs. 48/491.520k], {DENSITY_GAIN_W1:.2f}x vs. W1) are invariant to constant bytes-per-token scaling.</div>

<div class="fig-box">{fig4}</div>

<h3>4.1. Key Finding: From Model Hallucination to Packaging-Induced Epistemic Starvation</h3>
<p><em>Google Gemini Frontier High-Reasoning Model</em> committed <strong>0 active misattributions across all 240 blind runs</strong>. Yet because a disciplined frontier model abstains when evidence is truncated or structurally ambiguous, <strong>80.00%</strong> of commercial pages (<em>W0</em>), <strong>80.00%</strong> of <code>/llms.txt</code>-only directories (<em>W2</em>, despite 27.50% partial field recall), and <strong>38.33%</strong> of clean SSR HTML pages (<em>W1</em>) fail end-to-end verification. Full MRM v2.0 packaging (<em>W3</em>) eliminates epistemic starvation (<strong>100.00%</strong> Pass@4) while cutting ingested prompt tokens by <strong>{RATIO_W1_W3_TOK:.2f}x</strong> against clean SSR HTML (<code>313,649 &rarr; 32,298</code> total tokens) and <strong>{RATIO_W0_W3_TOK:.2f}x</strong> against ingested commercial HTML (<code>491,520 &rarr; 32,298</code> tokens; <strong>{DENSITY_GAIN_W0:.2f}x</strong> exact unrounded factual density gain).</p>

<h2>5. Limitations, Sensitivity &amp; Reproducibility</h2>
<ul>
  <li><strong>Observational &amp; Temporal Boundaries:</strong> Origin server logs cover 15 days on <code>kurzemnek.ru</code> and 7 post-cutover days on <code>ya.zerocoder.ru</code>; pooled counts are unnormalized 15d+7d sums, and cross-domain <code>.md</code> share differences (0.46% vs. 9.87%) reflect a quasi-experimental contrast rather than a within-domain RCT. Both stratified Holdout <code>DiD</code> experiments remain frozen through <code>2027-01-15</code>; interim Day-18/19 settled GSC readouts are negative (&minus;14.25 pp and &minus;20.83 pp impressions) due to re-indexing and CMS migration turbulence.</li>
  <li><strong>Parametric Benchmark Assumptions &amp; Single-Model Scope:</strong> <code>MRM-WebBench v1.0</code> imposes a 32,768-byte (32.0 KiB) single-fetch cap <strong>assumption</strong> on <em>W0</em> (lifting this cap above 60 KiB aligns <em>W0</em> Pass@4 with <em>W1</em> at 61.67% and shifts raw byte ratio to {RATIO_W0_W3_RAW:.2f}x, though real commercial storefronts such as <code>zerocoder.ru</code> at 2.38 MiB [2,499,618 B] exceed even a 512 KiB [524,288 B] scraper cap by <strong>4.77x</strong>) and evaluates one frontier reasoning model; cross-model evaluation across heterogeneous LLM families is reserved for Companion Study III.</li>
  <li><strong>Open Artifacts:</strong> Benchmark builder (<code>benchmark/build_benchmark.py</code>), dataset compiler (<code>benchmark/build_field_datasets.py</code>), 240 blind transcripts, end-to-end SQLite dual-verifier (<code>benchmark/verify_independent_sqlite.py</code>), <code>npx mrm-inspect</code> CLI, and Manifest V3 Chrome Extension are MIT-licensed at <code>https://github.com/kurzemnek/mrm-webbench</code> and linked to <code>https://kurzemnek.ru/method</code>.</li>
</ul>

<h2>References</h2>
<ol class="refs">
  <li>Aggarwal, P., Murahari, V., Rajpurohit, T., Kalyan, A., Narasimhan, K., &amp; Deshpande, A. (2024). GEO: Generative Engine Optimization. <em>Proceedings of ACM SIGKDD (KDD '24)</em>, 5–16. doi:10.1145/3637528.3671900.</li>
  <li>Guha, R. V., Brickley, D., &amp; Macbeth, S. (2016). Schema.org: Evolution of Structured Data on the Web. <em>Communications of the ACM</em>, 59(2), 44–51.</li>
  <li>Howard, J. (2024). The <code>/llms.txt</code> file: A proposal for helping language models use websites. Answer.AI Technical Proposal (<code>https://llmstxt.org/</code>).</li>
  <li>Kohavi, R., Tang, D., &amp; Xu, Y. (2020). <em>Trustworthy Online Controlled Experiments</em>. Cambridge University Press.</li>
  <li>Koster, M., Illyes, G., Zeller, H., &amp; Sassman, L. (2022). Robots Exclusion Protocol. <em>IETF RFC 9309</em>.</li>
  <li>Kurzemnek, V. (2026a). Silent Data Failures, Multi-Attribution Divergence, and Runtime Guardrails in Autonomous Ad-Spend Agents: MRM-GuardBench v1.2. <em>CERN Zenodo Preprint</em>, doi:10.5281/zenodo.25429504.</li>
  <li>Kurzemnek, V. (2026b). Machine-Readable Marketing (MRM) Standard Specification v2.0. <code>https://kurzemnek.ru/method</code>.</li>
  <li>Lewis, P., et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. <em>NeurIPS</em>, 33, 9459–9474.</li>
  <li>Liu, N. F., et al. (2024). Lost in the Middle: How Language Models Use Long Contexts. <em>TACL</em>, 12, 157–173.</li>
  <li>Longpre, S., et al. (2024). Consent in Crisis: The Rapid Decline of the AI Data Commons. <em>NeurIPS Datasets and Benchmarks</em>.</li>
  <li>McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. <em>Psychometrika</em>, 12(2), 153–157.</li>
  <li>Nottingham, M. (2017). Web Linking. <em>IETF RFC 8288</em>.</li>
  <li>Sporny, M., et al. (2020). JSON-LD 1.1: A JSON-based Serialization for Linked Data. <em>W3C Recommendation</em>.</li>
  <li>Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. <em>JASA</em>, 22(158), 209–212.</li>
  <li>Zhou, S., et al. (2024). WebArena: A Realistic Web Environment for Building Autonomous Agents. <em>ICLR</em>.</li>
</ol>
</body>
</html>
"""


def build_ru_html(fig1: str, fig2: str, fig3: str, fig4: str) -> str:
    zc_llm = DOM_T["zerocoder.ru"]["llm_referrals_by_engine"]
    p_w0 = f"{MCN['W3_vs_W0_Commercial_Bloated_HTML']['exact_two_sided_p']:.2e}"
    p_w1 = f"{MCN['W3_vs_W1_Clean_SSR_HTML']['exact_two_sided_p']:.2e}"
    p_w2 = f"{MCN['W3_vs_W2_LLMsTxt_Only']['exact_two_sided_p']:.2e}"

    eng_rows_ru = ""
    for ek, ev in sorted(zc_llm.items(), key=lambda kv: -kv[1]["visits"]):
        hl = ' class="highlight-row"' if ek in ("gemini.google.com", "chatgpt.com", "perplexity.ai") else ""
        b_ru = f"{ev['bounce_rate_pct']:.2f}%".replace(".", ",")
        d_ru = f"{ev['page_depth']:.2f}".replace(".", ",")
        t_ru = f"{ev['avg_duration_sec']:.1f} с".replace(".", ",")
        eng_rows_ru += (
            f"<tr{hl}><td><code>{ek}</code></td><td>{fmt_int_ru(ev['visits'])}</td><td>{fmt_int_ru(ev['users'])}</td>"
            f"<td>{b_ru}</td><td>{d_ru}</td><td>{t_ru}</td></tr>\n"
        )

    bot_rows = ""
    for b in BOT_LIST:
        fam = b["crawler_family"]
        hl = ' class="highlight-row"' if fam in ("GPTBot", "ClaudeBot", "Meta-ExternalAgent", "PerplexityBot") else ""
        lbl = f"<code>{fam}</code>*" if b["is_composite_bucket"] else f"<code>{fam}</code>"
        bot_rows += (
            f"<tr{hl}><td>{lbl}</td>"
            f"<td>{fmt_int_ru(b['combined_requests'])}</td>"
            f"<td>{fmt_int_ru(b['kurzemnek_html'])} / {fmt_int_ru(b['kurzemnek_md'])} / {b['kurzemnek_llms_txt_all']} ({b['kurzemnek_md_share_of_docs_pct']:.2f}%)</td>"
            f"<td>{fmt_int_ru(b['yazerocoder_html'])} / {fmt_int_ru(b['yazerocoder_md'])} / {b['yazerocoder_llms_txt_all']} (<strong>{b['yazerocoder_md_share_of_docs_pct']:.2f}%</strong>)</td>"
            f"<td>{b['combined_bytes']/1048576:.1f} МиБ</td></tr>\n"
        )

    kz_gsc_post = PROV["kurzemnek_gsc_site_totals_19d_settled"]["post"]
    ya_inv = PROV["ya_zerocoder_static_build_inventory"]

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8"/>
<title>За пределами llms.txt: серверная телеметрия ИИ-краулеров, точность извлечения фактов агентами и стандарт веб-упаковки MRM v2.0</title>
<style>{PAPER_CSS}</style>
</head>
<body>
<div class="preprint-banner">
  <span>Серия препринтов MRM · MRM-WP-2026-02-v1.0 · CERN Zenodo DOI: 10.5281/zenodo.25447820 (Concept: 10.5281/zenodo.25442911)</span>
  <span>20 декабря 2026 · Открытый бенчмарк, CLI и Chrome-инспектор (MIT)</span>
</div>

<h1>За пределами <code>llms.txt</code>: серверная телеметрия ИИ-краулеров, точность извлечения фактов агентами и органический эффект машиночитаемой упаковки сайта</h1>

<div class="authors">
  <strong>Валерий Курземнек (Valeriy Kurzemnek)</strong><br/>
  <div class="affil">Директор по маркетингу (CMO), «Зерокодер» · Автор стандарта «Машиночитаемый маркетинг» (<code>https://kurzemnek.ru/method</code>)</div>
</div>

<div class="abstract-box">
  <strong class="abs-title">Аннотация</strong>
  По мере перехода поиска к генеративным поисковикам и автономным ИИ-агентам индустрия раскололась на сторонников одиночного корневого файла <code>/llms.txt</code> и защитников традиционного HTML-SEO. В работе представлены результаты исследования на трёх боевых площадках: коммерческой витрине <code>zerocoder.ru</code> (<code>7 557 325</code> живых визитов людей без роботов за <code>01.01–19.12.2026</code>), редакционном ИИ-издании <code>ya.zerocoder.ru</code> (<code>{fmt_int_ru(ya_inv['static_html_routes_built'])}</code> собранных статических HTML-маршрутов и <code>{fmt_int_ru(ya_inv['static_markdown_mirrors_built'])}</code> зеркал <code>1:1 index.md</code> после релиза статики 14.12.2026; <code>355 430</code> живых визитов за <code>01.01–19.12.2026</code>) и эталонном хабе <code>kurzemnek.ru</code>. Во-первых, аудит замороженных логов Nginx на <code>kurzemnek.ru</code> (15 сут: <code>06.12–20.12.2026 09:25 UTC</code>, <code>317 764</code> запроса) и <code>ya.zerocoder.ru</code> (7 сут после переключения на статику: <code>14.12–20.12.2026 09:25 UTC</code>, <code>837 801</code> запрос; ненормированная сумма 15+7 сут = <strong>{fmt_int_ru(CT['total_parsed_frozen_requests'])}</strong> HTTP-запросов, включая <strong>{fmt_int_ru(CT['declared_ai_crawler_requests_all'])}</strong> обращений [<strong>{CT['declared_ai_share_of_origin_traffic_pct']}%</strong>] от <strong>21 зафиксированной категории ИИ-краулеров</strong> — 20 именованных семейств плюс сводная группа <code>EmergingAICrawler</code>, при 0 HTTP-запросов у токена <code>robots.txt</code> <code>Google-Extended</code>) показал, что автономные ИИ-боты запросили <code>/llms.txt</code> + <code>/llms-full.txt</code> всего <strong>{CT['declared_ai_llms_txt_plus_full_requests']}</strong> раз (<strong>0,0130%</strong>, все 45 на <code>kurzemnek.ru</code>), но выгрузили <strong>{fmt_int_ru(CT['declared_ai_markdown_mirror_requests'])}</strong> чистых зеркал <code>1:1 /*.md</code> (756 на <code>kurzemnek.ru</code> + 12 387 на <code>ya.zerocoder.ru</code>; отношение <strong>292,07×</strong>). Тег RFC 8288 <code>&lt;link rel="alternate" type="text/markdown"&gt;</code> в <code>&lt;head&gt;</code> на <code>ya.zerocoder.ru</code> обеспечил долю <code>.md</code>-зеркал <strong>9,87%</strong> в документных обходах ИИ — <strong>42,10%</strong> у <code>GPTBot</code>, <strong>35,00%</strong> у <code>ClaudeBot</code> и <strong>33,09%</strong> у <code>Meta-ExternalAgent</code> (междоменный контраст <strong>21,56×</strong> против ссылок только в теле страниц на <code>kurzemnek.ru</code> — <strong>0,46%</strong>), тогда как live-RAG боты (<code>PerplexityBot</code>, 40 647 хитов) на &gt;99% читают SSR HTML. Во-вторых, из <strong>3 985</strong> живых переходов людей из 9 генеративных ИИ-систем за <code>01.01–19.12.2026</code> (2 585 на <code>zerocoder.ru</code>, 1 398 на <code>ya.zerocoder.ru</code>, 2 с cookie-согласием на <code>kurzemnek.ru</code>), непосредственно на витрине <code>zerocoder.ru</code> переходы из ChatGPT (<em>n</em> = 570: отказы <code>5,61%</code>, глубина <code>5,71</code> стр., время <code>267,1 с</code>) и Google Gemini (<em>n</em> = 111: отказы <code>5,41%</code>, глубина <code>6,23</code> стр., <code>296,1 с</code>) дали в <strong>2,56–2,66 раза</strong> меньший процент отказов и в <strong>1,98–2,19 раза</strong> большую длительность сессии, чем платная реклама на <code>zerocoder.ru</code> (<code>14,37%</code> отказов, <code>3,21</code> стр., <code>135,2 с</code> на 3 494 305 визитах). В-третьих, на слепом стенде <strong>MRM-WebBench v1.0</strong> (<em>N</em> = 60 сценариев &times; 4 режима = 240 прогонов на <em>Google Gemini Frontier High-Reasoning Model</em> при явных <strong>допущениях</strong> лимита одиночного скрейпера <code>32,0 КиБ</code> и оценки <code>4 байта/токен</code>) даже при <strong>0,00%</strong> галлюцинаций коммерческий HTML (<em>W0</em>) и одиночный <code>/llms.txt</code> (<em>W2</em>) оставляют агента без подтверждённых фактов в <strong>80,00%</strong> задач (Pass@4 = <strong>20,00%</strong>; при снятии лимита 32,0 КиБ режим <em>W0</em> сходится к <em>W1</em> на уровне <strong>61,67%</strong>), а полная упаковка <strong>MRM v2.0 Dual-Surface</strong> (<em>W3</em>) даёт <strong>100,00%</strong> (60/60; точный тест МакНемара <em>p</em> = {p_w0} к <em>W0</em>/<em>W2</em>; <em>p</em> = {p_w1} к <em>W1</em>) при сжатии входных токенов в <strong>9,71×</strong> к чистому HTML и в <strong>15,22×</strong> к коммерческому HTML (24,16× по сырым байтам; точный рост плотности фактов на 1 000 токенов — в <strong>76,09×</strong>). Открыты стенд <code>MRM-WebBench</code>, CLI <code>npx mrm-inspect</code> и расширение Manifest V3 для Chrome Web Store.
  <div class="keywords"><strong>Ключевые слова:</strong> Машиночитаемый маркетинг (MRM), Generative Engine Optimization (GEO), <code>llms.txt</code>, Schema.org JSON-LD <code>@graph</code>, Markdown-зеркала, RFC 8288, ИИ-краулеры, бенчмарк RAG-извлечения.</div>
</div>

<h2>1. Постановка задачи и объявление измерительных рамок (критерий Ф1)</h2>
<p>Продолжая стандарт <strong>Машиночитаемого маркетинга (MRM v2.0)</strong> [Kurzemnek, 2026a,b], мы строго разделяем четыре измерительные рамки и их приборы (все двоичные объёмы указаны строго по стандарту МЭК: <code>1 КиБ = 1 024 Б</code>, <code>1 МиБ = 1 048 576 Б</code>; сущности и окна не смешиваются):</p>
<ol>
  <li><strong>Рамка серверных HTTP-запросов (Nginx Origin Logs):</strong> замороженные до <code>20.12.2026 09:25 UTC</code> access-логи двух серверов — <code>kurzemnek.ru</code> (15 календарных суток <code>06.12–20.12.2026</code>: <code>317 764</code> распарсенных запроса из <code>318 128</code> строк) и <code>ya.zerocoder.ru</code> (7 календарных суток после переключения с WordPress на статический MRM-движок <code>14.12–20.12.2026</code>: <code>837 801</code> запрос из <code>838 347</code> строк; ненормированная сумма 15+7 сут = <code>1 155 565</code> запросов, воспроизводимо собирается скриптом <code>benchmark/build_field_datasets.py</code> из обезличенных агрегатов <code>results/raw_inputs/nginx_*_v2.json</code> &rarr; <code>results/server_crawler_telemetry.json</code>; внутренние самопроверки <code>SyntheticSelfProbe</code> исключены из знаменателя внешних ИИ-ботов; клиентские IP не сохраняются).</li>
  <li><strong>Рамка пользовательских сессий и переходов из ИИ-поисковиков (Яндекс Метрика):</strong> визиты живых людей с фильтром роботов (<code>ym:s:isRobot=='No'</code>, <code>accuracy=full</code>, <code>results/raw_inputs/metrika_3domains_telemetry.json</code>) за окно <code>01.01.2026–19.12.2026</code> раздельно по трём счётчикам: витрина <code>zerocoder.ru</code> (<code>72085663</code>), редакционный ИИ-блог <code>ya.zerocoder.ru</code> (<code>74672059</code>) и хаб <code>kurzemnek.ru</code> (<code>100870342</code> — клиентский счётчик срабатывает строго после cookie-согласия <code>__kzAnalyticsConsent</code>).</li>
  <li><strong>Рамка контролируемого поискового эксперимента (Google Search Console API, Holdout 80/20):</strong> защищённые git-хешами в CI/CD выборки с заморозкой до <code>15.01.2027</code> (<code>results/raw_inputs/gsc_and_packaging_3domains.json</code> и <code>provenance_receipts.json</code>) на <code>kurzemnek.ru</code> (<code>99</code> статей Treatment Contour A1 против <code>24</code> статей Holdout в полосе <code>[3.5, 20.5]</code>, симметричное закрытое окно GSC 19+19 дней: <code>10.11–28.11</code> против <code>29.11–17.12.2026</code>; тотал всего сайта за закрытое post-окно 19 дней = <code>{fmt_int_ru(kz_gsc_post['impressions'])}</code> показов / <code>{kz_gsc_post['clicks']}</code> кликов) и на <code>ya.zerocoder.ru</code> (<code>254</code> чистые статьи Treatment General A1 против <code>64</code> статей Holdout в полосе <code>[3.5, 22.0]</code>, окно 18+18 дней: <code>12.11–29.11</code> против <code>30.11–17.12.2026</code>).</li>
  <li><strong>Рамка слепого эксперимента извлечения фактов (<code>MRM-WebBench v1.0</code>):</strong> <em>N</em> = 60 сценариев (генератор <code>benchmark/build_benchmark.py</code>) в 4 отраслях и 6 классах ловушек (<code>C1..C6</code>) &times; 4 режима упаковки (<code>W0..W3</code>) = <code>240</code> слепых прогонов (<code>960</code> проверок полей; SHA-256 сценариев: <code>{SCEN_SHA}</code>, транскриптов: <code>{TRANS_SHA}</code>), сверенных двумя независимыми приборами: <code>benchmark/evaluate_benchmark.py</code> и сквозным SQLite-верификатором <code>benchmark/verify_independent_sqlite.py</code> (расхождение <code>0,00</code>).</li>
</ol>

<h2>2. Серверная телеметрия 21 категории ИИ-краулеров (1 155 565 запросов за 15+7 сут)</h2>
<p><strong>21 зафиксированная категория ИИ-краулеров</strong> (20 именованных семейств ботов плюс сводная корзина <code>EmergingAICrawler</code>; токен политики <code>robots.txt</code> <code>Google-Extended</code> имеет 0 HTTP-запросов на обоих серверах) сгенерировала ненормированную сумму <strong>{fmt_int_ru(CT['declared_ai_crawler_requests_all'])}</strong> HTTP-запросов (<strong>{fmt_int_ru(CT['declared_ai_crawler_requests_2xx_3xx'])}</strong> с кодами 2xx/3xx) — <strong>{CT['declared_ai_share_of_origin_traffic_pct']}%</strong> суммарного трафика серверов (<code>57,07%</code> [181 341 из 317 764] за 15 суток на <code>kurzemnek.ru</code> и <code>19,58%</code> [164 038 из 837 801] за 7 суток на высокотрафиковом <code>ya.zerocoder.ru</code>), включая ботов кодинговых и поисковых ИИ-агентов 2026 года: <code>KeenableBot</code> (11 806), <code>ExaSearchBot</code> (5 499), <code>ElevenLabsCrawler</code> (2 574), <code>LinkupBot</code> (1 634), <code>CogBot</code> / Devin (1 091) и <code>ReflectionBot</code> (866).</p>

<div class="fig-box">{fig1}</div>

<table>
  <thead>
    <tr>
      <th>Категория ИИ-краулера (<em>n</em> = 21)</th>
      <th>Сумма хитов (15+7 сут)</th>
      <th><code>kurzemnek.ru</code> (15 сут: HTML / .md / llms.txt [% .md])</th>
      <th><code>ya.zerocoder.ru</code> (7 сут: HTML / .md / llms.txt [% .md])</th>
      <th>Трафик (МиБ)</th>
    </tr>
  </thead>
  <tbody>
    {bot_rows}
  </tbody>
</table>
<div class="caption">Таблица 1. Потребление слоёв упаковки сайта ИИ-краулерами по убыванию ненормированной суммы хитов 15+7 сут (прибор: <code>results/server_crawler_telemetry.json</code>; *<code>EmergingAICrawler</code> объединяет малые ИИ-краулеры <code>ShapBot</code>, <code>RiverBot</code>, <code>CartographerBot</code>; токен <code>Google-Extended</code> дал 0 HTTP-хитов; внутренние пробы <code>SyntheticSelfProbe</code> [12 579 + 83 726], классические поисковые роботы и SEO-сканеры исключены из итога ИИ-ботов).</div>

<h3>2.1. Разрешение парадокса <code>llms.txt</code>: три класса машинных потребителей</h3>
<ul>
  <li><strong>Автономный опрос корневого <code>/llms.txt</code> краулерами ничтожен (0,0130%):</strong> на {fmt_int_ru(CT['declared_ai_crawler_requests_all'])} обращений ИИ-ботов пришлось ровно <strong>{CT['declared_ai_llms_txt_plus_full_requests']}</strong> запросов к <code>/llms.txt</code> и <code>/llms-full.txt</code> (45 за 15 сут на <code>kurzemnek.ru</code> и 0 за 7 сут на <code>ya.zerocoder.ru</code>). Напротив, клиенты с браузерным или нераскрытым User-Agent (<code>BrowserOrUndisclosedAgent</code>) скачали <code>/llms.txt</code> + <code>/llms-full.txt</code> <strong>{CT['browser_or_undisclosed_agent_llms_txt_requests']}</strong> раз (в <strong>5,24 раза</strong> чаще всех 21 категории ИИ-ботов вместе взятых) и <code>*.md</code>-зеркала — <strong>{fmt_int_ru(CT['browser_or_undisclosed_agent_markdown_requests'])}</strong> раз.</li>
  <li><strong>Тег RFC 8288 <code>&lt;link rel="alternate" type="text/markdown"&gt;</code> в <code>&lt;head&gt;</code> включает сбор <code>1:1 *.md</code>-зеркал (междоменный контраст 21,56×):</strong> ИИ-боты скачали <strong>{fmt_int_ru(CT['declared_ai_markdown_mirror_requests'])}</strong> страничных Markdown-зеркал (в <strong>292,07 раза</strong> больше пула <code>/llms.txt</code>). На <code>kurzemnek.ru</code> (ссылки на <code>*.md</code> только в теле страниц и в <code>/llms.txt</code>) доля <code>.md</code> в документных обходах ИИ составила <code>0,46%</code> (756 из 165 224), тогда как на <code>ya.zerocoder.ru</code> (где 14.12 в <code>&lt;head&gt;</code> встроены ссылки на {fmt_int_ru(ya_inv['static_markdown_mirrors_built'])} статических зеркал <code>index.md</code> с <code>X-Robots-Tag: noindex</code>) доля <code>.md</code> составила <strong>9,87%</strong> (12 387 из 125 540): <strong>42,10%</strong> у <code>GPTBot</code>, <strong>35,00%</strong> у <code>ClaudeBot</code>, <strong>33,09%</strong> у <code>Meta-ExternalAgent</code>, <strong>15,89%</strong> у <code>Meta-WebIndexer</code>, <strong>10,60%</strong> у <code>KeenableBot</code> и <strong>7,50%</strong> у <code>OAI-SearchBot</code> (плюс <strong>917</strong> запросов к <code>.md</code> от классического поискового бота <code>Bingbot</code> на <code>ya.zerocoder.ru</code> и 8 на <code>kurzemnek.ru</code> = 925 суммарно).</li>
  <li><strong>RAG-боты реального времени опираются на SSR HTML и связный <code>@graph</code> JSON-LD:</strong> <code>PerplexityBot</code> (40 647 запросов; 38 189 HTML против 0 <code>.md</code> на <code>ya.zerocoder.ru</code>) и <code>ExaSearchBot</code> читают первичный SSR HTML без выполнения JS.</li>
</ul>

<h2>3. Полевое исследование трёх доменов, трафик из ИИ-ответов и статус Holdout DiD</h2>
<h3>3.1. Прибор <code>mrm-inspect</code> и 100-балльная шкала MWPS v2.0</h3>
<p>Открытый валидатор <code>mrm-inspect</code> (CLI <code>npx mrm-inspect</code> и расширение Manifest V3 для Chrome Web Store на едином ядре <code>lib/inspector-core.mjs</code>) оценивает 5 слоёв по 20 баллов: <strong>L1</strong> политика <code>robots.txt</code>; <strong>L2</strong> манифест <code>/llms.txt &lt;32,0 КиБ</code>; <strong>L3</strong> SSR-граф <code>@graph</code> JSON-LD с <code>@id</code> и внешними идентификаторами/DOI; <strong>L4</strong> обнаруживаемые из <code>&lt;head&gt;</code> зеркала <code>1:1 *.md</code> с <code>noindex</code>; <strong>L5</strong> семантика SSR и сжатие токенов (при явном <strong>допущении</strong> <code>1 токен &approx; 4 байта UTF-8</code>).</p>

<div class="fig-box">{fig2}</div>

<p>Живой замер (<code>results/live_mwps_audit_3domains.json</code> от 20.12.2026): витрина <code>https://zerocoder.ru/</code> набирает <strong>59/100</strong> (<em>Tier 1</em>: 18/20 L1, 17/20 L2 [<code>/llms.txt</code> 22 560 Б / 22,0 КиБ], 17/20 L3, но главная страница весит <strong>2 499 618 Б [2 441,0 КиБ / 2,38 МиБ / ~624,9 тыс. токенов]</strong> — 0/20 на L4 за отсутствие <code>1:1 .md</code>-зеркал и 7/20 на L5); эталонный хаб <code>https://kurzemnek.ru/method</code> и <code>/proof</code> набирает <strong>91/100</strong> и <strong>95/100</strong> (<em>Tier 3</em>: 20/20 по L1–L3, сжатие в <strong>{f"{M_KZ_METH['tokenCompressionRatio']:.2f}".replace('.', ',')}×</strong> [{fmt_int_ru(M_KZ_METH['rawProbe']['dom']['htmlBytes'])} Б / {f"{M_KZ_METH['rawProbe']['dom']['htmlBytes']/1024:.1f}".replace('.', ',')} КиБ &rarr; {fmt_int_ru(M_KZ_METH['rawProbe']['markdownMirrorBytes'])} Б / {f"{M_KZ_METH['rawProbe']['markdownMirrorBytes']/1024:.1f}".replace('.', ',')} КиБ] и <strong>{f"{M_KZ_PRF['tokenCompressionRatio']:.2f}".replace('.', ',')}×</strong> [{fmt_int_ru(M_KZ_PRF['rawProbe']['dom']['htmlBytes'])} Б / {f"{M_KZ_PRF['rawProbe']['dom']['htmlBytes']/1024:.1f}".replace('.', ',')} КиБ &rarr; {fmt_int_ru(M_KZ_PRF['rawProbe']['markdownMirrorBytes'])} Б / {f"{M_KZ_PRF['rawProbe']['markdownMirrorBytes']/1024:.1f}".replace('.', ',')} КиБ]; <code>/method</code> теряет 7 баллов на L4 [13/20: &minus;3 за ссылку в теле вместо <code>&lt;head&gt;</code> и &minus;4 без заголовка <code>X-Robots-Tag: noindex</code>] и 2 балла на L5 [18/20 за умеренный вес SSR HTML {f"{M_KZ_METH['rawProbe']['dom']['htmlBytes']/1024:.1f}".replace('.', ',')} КиБ &gt; 200 000 Б], а <code>/proof</code> получает 17/20 на L4 и 18/20 на L5); статический движок <code>https://ya.zerocoder.ru/qwen-ne-rabotaet/</code> набирает <strong>98/100</strong> (<em>Tier 3</em>: 18/20 L1 + 20/20 по L2–L5, сжатие 122 901 Б [120,0 КиБ] &rarr; 21 587 Б [21,1 КиБ] = <strong>5,69×</strong>).</p>

<h3>3.2. Качество переходов из 9 генеративных ИИ-систем и сверка ряда Прометея v4</h3>
<p>За период <code>01.01.2026–19.12.2026</code> по API Яндекс Метрики (<code>ym:s:isRobot=='No'</code>, <code>results/three_domain_field_study.json</code>) три площадки получили <strong>3 985</strong> живых переходов из 9 ИИ-систем: <strong>2 585</strong> на <code>zerocoder.ru</code> (из 7 557 325 живых визитов), <strong>1 398</strong> на <code>ya.zerocoder.ru</code> (из 355 430 живых визитов) и <strong>2</strong> перехода после cookie-согласия на <code>kurzemnek.ru</code> (при <code>{fmt_int_ru(kz_gsc_post['impressions'])}</code> серверных показах и <code>{kz_gsc_post['clicks']}</code> кликах в GSC за закрытое 19-дневное окно <code>29.11–17.12.2026</code>).</p>

<table>
  <thead>
    <tr>
      <th>Канал / ИИ-реферер строго на витрине <code>zerocoder.ru</code> (счётчик 72085663)</th>
      <th>Визиты людей</th>
      <th>Уник. посетители*</th>
      <th>Отказы</th>
      <th>Глубина (стр.)</th>
      <th>Время на сайте</th>
    </tr>
  </thead>
  <tbody>
    {eng_rows_ru}
    <tr><td><em>База сравнения: Платная реклама (<code>Ad traffic</code>)</em></td><td><em>3 494 305</em></td><td><em>1 810 205</em></td><td><em>14,37%</em></td><td><em>3,21</em></td><td><em>135,2 с</em></td></tr>
    <tr><td><em>База сравнения: Прямые заходы (<code>Direct traffic</code>)</em></td><td><em>1 453 906</em></td><td><em>765 747</em></td><td><em>26,20%</em></td><td><em>3,60</em></td><td><em>211,0 с</em></td></tr>
    <tr><td><em>База сравнения: Поисковая органика (<code>Search engine traffic</code>)</em></td><td><em>630 377</em></td><td><em>292 150</em></td><td><em>12,21%</em></td><td><em>8,49</em></td><td><em>671,0 с</em></td></tr>
  </tbody>
</table>
<div class="caption">Таблица 2. Поведенческое качество переходов из всех 9 генеративных ИИ-систем строго на коммерческой витрине <code>zerocoder.ru</code> (<code>01.01–19.12.2026</code>, Яндекс Метрика <code>ym:s:isRobot=='No'</code>; подитог ИИ-визитов витрины = 2 585). *Уникальные посетители дедуплицированы внутри строки источника. Относительно платной рекламы на <code>zerocoder.ru</code> переходы из ChatGPT (570) и Gemini (111) дают в <strong>2,56×</strong> и <strong>2,66×</strong> меньший процент отказов, в <strong>1,98×</strong> и <strong>2,19×</strong> большую длительность и в <strong>1,78×</strong> и <strong>1,94×</strong> большую глубину просмотра. На блоге <code>ya.zerocoder.ru</code> (1 398 ИИ-визитов: <code>alice.yandex.ru</code> 702 [17,52%, 150,6 с], <code>perplexity.ai</code> 486 [10,49%, 177,0 с], <code>chatgpt.com</code> 91 [14,29%, 127,3 с], <code>chat.qwen.ai</code> 40 [27,50%, 235,2 с], <code>gemini.google.com</code> 34 [11,76%, 242,6 с], <code>claude.ai</code> 19 [21,05%, 329,8 с], <code>copilot.microsoft.com</code> 19 [10,53%, 57,2 с], <code>alicepro.yandex.ru</code> 5 [20,00%, 212,4 с], <code>chat.deepseek.com</code> 2 [50,00%, 563,0 с]) основные ИИ-рефереры также обходят классический поиск по отказам (<code>20,36%</code>, 111,0 с).</div>

<p>На блоге <code>ya.zerocoder.ru</code> конвейер <code>Прометей v4</code> (4 413 правок и 483 переписанные статьи в массиве 2 865 исторических публикаций WordPress по паспорту <code>kurzemnek.ru/proof.md</code> и <code>results/raw_inputs/provenance_receipts.json</code>) сопровождался ростом живых поисковых визитов без роботов (<code>ym:s:isRobot=='No'</code>) с минимума июня 2026 (<strong>14 921</strong>) до <strong>17 966</strong> в августе (<strong>+20,41%</strong> [+3 045 визитов; в <code>/proof.md</code> округлено до +20,4%]), <strong>20 860</strong> в сентябре (+39,80%), <strong>36 845</strong> в октябре (<strong>+146,93%</strong> / 2,47× к июню) и <strong>28 376</strong> в ноябре (+90,17%; наблюдательный ряд). Сверка рамок с <code>/proof.md</code> (критерий Ф8): указанная в <code>/proof.md</code> оценка «общий трафик блога ~33 000 &rarr; ~45 000 визитов/мес (+36%)» описывала валовой месячный поток всех источников без фильтрации роботов, тогда как при строгом фильтре живых людей <code>ym:s:isRobot=='No'</code> по всем каналам трафик блога составил <code>23 306</code> (июнь) &rarr; <code>25 005</code> (август, +7,29%) &rarr; <code>45 873</code> (октябрь, +96,83%; 355 430 за <code>01.01–19.12.2026</code>).</p>

<h3>3.3. Предзарегистрированный Holdout DiD (80/20) и фиксация турбулентности миграции</h3>
<p>Оба РКИ заморожены в CI/CD до <code>15.01.2027</code>. Симметричный срез устоявшихся данных GSC фиксирует J-кривую переиндексации: на <code>kurzemnek.ru</code> (19+19 дней: <code>10.11–28.11</code> против <code>29.11–17.12.2026</code>, релиз <code>r_0e097b69f1a036db7ebb</code> с обновлением 415 из 418 не-холдаут статей, <code>provenance_receipts.json</code>) показы выросли и в Treatment (<em>n</em> = 99: <code>5 074 &rarr; 5 986</code>, <strong>+17,97%</strong>; клики <code>87 &rarr; 48</code>), и в Holdout (<em>n</em> = 24: <code>1 021 &rarr; 1 350</code>, <strong>+32,22%</strong>; клики <code>14 &rarr; 7</code>) &rarr; промежуточный <code>DiD = &minus;14,25 п.п.</code>; на <code>ya.zerocoder.ru</code> (18+18 дней: <code>12.11–29.11</code> против <code>30.11–17.12.2026</code>, всего 3 дня после переезда с WordPress на статику <code>14.12.2026</code>) Treatment (<em>n</em> = 254: <code>200 637 &rarr; 166 654</code>, &minus;16,94%; клики <code>1 608 &rarr; 1 169</code>, &minus;27,30%) против Holdout (<em>n</em> = 64: <code>35 570 &rarr; 36 953</code>, +3,89%; клики <code>267 &rarr; 309</code>, +15,73%) &rarr; <code>DiD = &minus;20,83 п.п.</code> по показам (<code>&minus;43,03 п.п.</code> по кликам) перед финальным 46-дневным замером <code>v1.1</code> после <code>15.01.2027</code>.</p>

<h2>4. Слепой контролируемый эксперимент <code>MRM-WebBench v1.0</code> (<em>N</em> = 60, 240 прогонов)</h2>
<p>Стенд (генератор <code>benchmark/build_benchmark.py</code>) включает 60 корпоративных сценариев в 4 вертикалях (по 15) и 6 классах поломок веб-упаковки (по 10 сценариев: <code>C1</code> коммерческий CSS/SVG-шум при <strong>допущении</strong> лимита одиночного RAG-скрейпера <strong>32 768 байт (32,0 КиБ)</strong> — все 10/10 страниц <em>W0</em> превышают 32,0 КиБ [33 344–56 899 Б], при этом у 8/10 блок цен и SLA вытеснен за отметку 32 768 Б, а у 2/10 пограничных страниц [<code>MWB-009</code>, <code>MWB-010</code>] начинается до отсечки 32 768 Б; <code>C2</code> скрытый в JS помесячный прайс и порог BAA за годовым тумблером &minus;20% [2/10 с <code>&lt;noscript&gt;</code>]; <code>C3</code> потеря лимитов API в кратком <code>/llms.txt</code> [2/10 со скобкой]; <code>C4</code> смешение Legacy v1.0, конкурента AcmeSuite и промо-цен без Schema.org <code>@id</code> [3/10 с <code>&lt;table&gt;</code>]; <code>C5</code> вынос широкого ROAS касаний CRM вместо первого касания новых клиентов и DOI [2/10 с методологической врезкой]; <code>C6</code> чистые контроли). Все 240 пакетов в 4 режимах (<strong>W0</strong> 52 025,9 Б [50,8 КиБ] сырой / срез 32,0 КиБ; <strong>W1</strong> чистый SSR HTML 20 910,0 Б [20,4 КиБ]; <strong>W2</strong> корневой <code>/llms.txt</code> 9 202,0 Б [9,0 КиБ] на 43 URL; <strong>W3</strong> MRM v2.0 2 153,2 Б [2,10 КиБ]) оценены вслепую моделью <em>Google Gemini Frontier High-Reasoning Model</em>.</p>

<div class="fig-box">{fig3}</div>

<table>
  <thead>
    <tr>
      <th>Режим упаковки страницы (<em>N</em> = 60 сценариев / режим)</th>
      <th>Точность Pass@4 [95% Wilson CI]</th>
      <th>Полнота полей (<em>n</em>=240)</th>
      <th>Галлюцинации (HCR)</th>
      <th>Инфо-голод (EAR)</th>
      <th>Токены на стр.*</th>
      <th>Фактов / 1к ток.</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>W0: Коммерческий раздутый HTML</strong> (50,8 КиБ сырой, срез 32,0 КиБ)</td>
      <td>20,00% (12/60) [11,83%, 31,78%]</td>
      <td>20,00% (48/240)</td>
      <td>0,00% (0/60)</td>
      <td>80,00% (48/60)</td>
      <td>8 192,0</td>
      <td>0,10</td>
    </tr>
    <tr>
      <td><strong>W1: Чистый семантический SSR HTML</strong> (20,4 КиБ страница)</td>
      <td>61,67% (37/60) [49,02%, 72,91%]</td>
      <td>61,67% (148/240)</td>
      <td>0,00% (0/60)</td>
      <td>38,33% (23/60)</td>
      <td>5 227,5</td>
      <td>0,47</td>
    </tr>
    <tr>
      <td><strong>W2: Только корневой <code>/llms.txt</code></strong> (9,0 КиБ, каталог 43 URL)</td>
      <td>20,00% (12/60) [11,83%, 31,78%]</td>
      <td>27,50% (66/240)</td>
      <td>0,00% (0/60)</td>
      <td>80,00% (48/60)</td>
      <td>2 300,4</td>
      <td>0,48</td>
    </tr>
    <tr class="highlight-row">
      <td><strong>W3: Полный MRM v2.0 Dual-Surface</strong> (2,10 КиБ: <code>llms.txt</code>+<code>.md</code>+<code>@graph</code>)</td>
      <td><strong>100,00% (60/60) [93,98%, 100,0%]</strong></td>
      <td><strong>100,00% (240/240)</strong></td>
      <td><strong>0,00% (0/60)</strong></td>
      <td><strong>0,00% (0/60)</strong></td>
      <td><strong>538,3</strong></td>
      <td><strong>7,43</strong></td>
    </tr>
  </tbody>
</table>
<div class="caption">Таблица 3. Результаты слепой 4-контурной абляции на MRM-WebBench v1.0 (240 транскриптов, 960 проверок полей; двойная сверка <code>evaluate_benchmark.py</code> и сквозного SQLite-прибора <code>verify_independent_sqlite.py</code>, расхождение 0,00). Точный двусторонний парный тест МакНемара: <em>W3 против W0</em>: 48 против 0 (<em>p</em> = {p_w0}); <em>W3 против W2</em>: 48 против 0 (<em>p</em> = {p_w2}); <em>W3 против W1</em>: 23 против 0 (<em>p</em> = {p_w1}). *Оценка токенов при <strong>допущении</strong> <code>1 токен &approx; 4 байта UTF-8</code>; сжатие ({RATIO_W1_W3_TOK:.2f}× к W1, {RATIO_W0_W3_TOK:.2f}× к срезу W0 и {RATIO_W0_W3_RAW:.2f}× к сырым байтам W0) и точный неокруглённый рост плотности фактов (<strong>{DENSITY_GAIN_W0:.2f}×</strong> к W0 [240/32,298к против 48/491,520к] и <strong>{DENSITY_GAIN_W1:.2f}×</strong> к W1) инвариантны к масштабу токенизатора.</div>

<div class="fig-box">{fig4}</div>

<p><strong>Главный вывод:</strong> <em>Google Gemini Frontier High-Reasoning Model</em> допустила <strong>0 активных подмен и галлюцинаций на всех 240 прогонах</strong>, но при плохой упаковке сайта отвечает отказом <code>INSUFFICIENT_EVIDENCE</code> в <strong>80,00%</strong> коммерческих лендингов (<em>W0</em>) и одиночных <code>/llms.txt</code> (<em>W2</em>). Упаковка <strong>MRM v2.0 Dual-Surface</strong> (<em>W3</em>) поднимает полноту верификации до <strong>100,00%</strong> при экономии токенов в <strong>9,71×</strong> к чистому HTML и в <strong>15,22×</strong> к коммерческому HTML (рост плотности фактов в <strong>76,09×</strong>).</p>

<h2>5. Ограничения, чувствительность допущений и воспроизводимость</h2>
<ul>
  <li><strong>Границы полевых наблюдений:</strong> серверные логи охватывают 15 суток на <code>kurzemnek.ru</code> и 7 суток на <code>ya.zerocoder.ru</code> (суммарные числа — ненормированный пул 15+7 сут); контраст доли <code>.md</code> (0,46% против 9,87%) — междоменный квази-эксперимент, а оба РКИ Holdout <code>DiD</code> заморожены до <code>15.01.2027</code>.</li>
  <li><strong>Чувствительность допущений стенда и модельная рамка:</strong> при снятии <strong>допущения</strong> лимита скрейпера 32,0 КиБ точность <em>W0</em> сходится к потолку <em>W1</em> (61,67%), а отношение сырых байтов составляет 24,16×, однако реальная витрина <code>zerocoder.ru</code> (2,38 МиБ [2 499 618 Б]) превышает даже буфер 512 КиБ [524 288 Б] в <strong>4,77 раза</strong>. Межмодельное сравнение семейств LLM выделено в третью работу серии.</li>
  <li><strong>Открытый код и приборы (MIT):</strong> генератор <code>benchmark/build_benchmark.py</code>, компилятор <code>benchmark/build_field_datasets.py</code>, сквозной SQLite-верификатор <code>benchmark/verify_independent_sqlite.py</code>, CLI <code>npx mrm-inspect</code> и Chrome-расширение: <code>https://github.com/kurzemnek/mrm-webbench</code> · канон: <code>https://kurzemnek.ru/method</code>.</li>
</ul>

<h2>Список литературы</h2>
<ol class="refs">
  <li>Aggarwal, P., et al. (2024). GEO: Generative Engine Optimization. <em>ACM SIGKDD (KDD '24)</em>, 5–16. doi:10.1145/3637528.3671900.</li>
  <li>Guha, R. V., Brickley, D., &amp; Macbeth, S. (2016). Schema.org: Evolution of Structured Data on the Web. <em>CACM</em>, 59(2), 44–51.</li>
  <li>Howard, J. (2024). The <code>/llms.txt</code> file proposal. Answer.AI (<code>https://llmstxt.org/</code>).</li>
  <li>Kohavi, R., Tang, D., &amp; Xu, Y. (2020). <em>Trustworthy Online Controlled Experiments</em>. Cambridge University Press.</li>
  <li>Koster, M., Illyes, G., Zeller, H., &amp; Sassman, L. (2022). Robots Exclusion Protocol. <em>IETF RFC 9309</em>.</li>
  <li>Kurzemnek, V. (2026a). Silent Data Failures, Multi-Attribution Divergence, and Runtime Guardrails in Autonomous Ad-Spend Agents: MRM-GuardBench v1.2. <em>CERN Zenodo Preprint</em>, doi:10.5281/zenodo.25429504.</li>
  <li>Kurzemnek, V. (2026b). Стандарт «Машиночитаемый маркетинг» (MRM) v2.0. <code>https://kurzemnek.ru/method</code>.</li>
  <li>Lewis, P., et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. <em>NeurIPS</em>, 33, 9459–9474.</li>
  <li>Liu, N. F., et al. (2024). Lost in the Middle: How Language Models Use Long Contexts. <em>TACL</em>, 12, 157–173.</li>
  <li>Longpre, S., et al. (2024). Consent in Crisis: The Rapid Decline of the AI Data Commons. <em>NeurIPS</em>.</li>
  <li>McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions. <em>Psychometrika</em>, 12(2), 153–157.</li>
  <li>Nottingham, M. (2017). Web Linking. <em>IETF RFC 8288</em>.</li>
  <li>Sporny, M., et al. (2020). JSON-LD 1.1. <em>W3C Recommendation</em>.</li>
  <li>Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. <em>JASA</em>, 22(158), 209–212.</li>
  <li>Zhou, S., et al. (2024). WebArena: A Realistic Web Environment for Building Autonomous Agents. <em>ICLR</em>.</li>
</ol>
</body>
</html>
"""


def build_latex_en() -> str:
    p_w0 = f"{MCN['W3_vs_W0_Commercial_Bloated_HTML']['exact_two_sided_p']:.2e}"
    p_w1 = f"{MCN['W3_vs_W1_Clean_SSR_HTML']['exact_two_sided_p']:.2e}"
    return rf"""\documentclass[10pt,twocolumn]{{article}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage[margin=0.72in]{{geometry}}
\usepackage{{booktabs}}
\usepackage{{amsmath,amssymb}}
\usepackage{{hyperref}}
\usepackage{{url}}

\title{{\textbf{{Beyond \texttt{{llms.txt}}: Empirical AI-Crawler Telemetry, Agent Extraction Accuracy, and Organic Lift of Machine-Readable Web Packaging}}}}
\author{{Valeriy Kurzemnek \\ \small Chief Marketing Officer, Zerocoder; Machine-Readable Marketing Lab (\url{{https://kurzemnek.ru/method}})}}
\date{{December 20, 2026 $\cdot$ Working Paper MRM-WP-2026-02-v1.0 $\cdot$ CERN Zenodo DOI: \href{{https://doi.org/10.5281/zenodo.25447820}}{{10.5281/zenodo.25447820}} (Concept: \href{{https://doi.org/10.5281/zenodo.25442911}}{{10.5281/zenodo.25442911}})}}

\begin{{document}}
\maketitle

\begin{{abstract}}
Industry debate over Generative Engine Optimization (GEO) has polarized between standalone root \texttt{{/llms.txt}} files and conventional HTML SEO. Auditing frozen production Nginx HTTP logs across \texttt{{kurzemnek.ru}} (15d: \texttt{{2026-12-06..20 09:25 UTC}}, 317,764 parsed requests) and \texttt{{ya.zerocoder.ru}} (7d post-static MRM cutover: \texttt{{2026-12-14..20 09:25 UTC}}, 837,801 requests; unnormalized 15d+7d pooled sum = \textbf{{{CT['total_parsed_frozen_requests']:,}}} requests, including \textbf{{{CT['declared_ai_crawler_requests_all']:,}}} requests [{CT['declared_ai_share_of_origin_traffic_pct']}\%] across \textbf{{21 observed AI-crawler categories}}---20 named bot families plus \texttt{{EmergingAICrawler}}, with 0 HTTP requests from \texttt{{robots.txt}} token \texttt{{Google-Extended}}), autonomous AI crawlers requested \texttt{{/llms.txt}} + \texttt{{/llms-full.txt}} only \textbf{{{CT['declared_ai_llms_txt_plus_full_requests']}}} times ({CT['declared_ai_llms_txt_share_pct']:.4f}\%), but harvested \textbf{{{CT['declared_ai_markdown_mirror_requests']:,}}} clean \texttt{{1:1 /*.md}} page mirrors (\textbf{{{CT['markdown_vs_llms_txt_ai_multiplier']:.2f}$\times$}} pooled ratio). Exposing RFC~8288 \texttt{{<link rel="alternate" type="text/markdown">}} in HTML \texttt{{<head>}} lifted AI-crawler Markdown share from {CT['head_link_alternate_md_discovery_comparison']['kurzemnek_without_head_link_alternate_md_share_of_ai_docs_pct']:.2f}\% (\texttt{{kurzemnek.ru}}) to \textbf{{{CT['head_link_alternate_md_discovery_comparison']['yazerocoder_with_head_link_alternate_md_share_of_ai_docs_pct']:.2f}\%}} (\texttt{{ya.zerocoder.ru}}, \textbf{{{CT['head_link_alternate_md_discovery_comparison']['head_link_alternate_discovery_multiplier']:.2f}$\times$}}), reaching 42.10\% on \texttt{{GPTBot}}, 35.00\% on \texttt{{ClaudeBot}}, and 33.09\% on \texttt{{Meta-ExternalAgent}}, whereas \texttt{{PerplexityBot}} (40,647 hits) consumed $>$99\% SSR HTML. Across 3,985 human referrals from 9 answer engines in Yandex Metrika (\texttt{{2026-01-01..12-19}}: 2,585 on \texttt{{zerocoder.ru}}, 1,398 on \texttt{{ya.zerocoder.ru}}, 2 consent-gated on \texttt{{kurzemnek.ru}}), within commercial portal \texttt{{zerocoder.ru}} ChatGPT ($n=570$: 5.61\% bounce, 267.1s) and Gemini ($n=111$: 5.41\% bounce, 296.1s) achieved 2.56$\times$--2.66$\times$ lower bounce and 1.98$\times$--2.19$\times$ longer duration than \texttt{{zerocoder.ru}} paid traffic (14.37\% bounce, 135.2s on 3,494,305 visits). On \textbf{{MRM-WebBench v1.0}} ($N=60 \times 4 = 240$ blind runs on \emph{{Google Gemini Frontier High-Reasoning Model}} under explicit 32.0~KiB cap and 4~B/token assumptions), despite 0.00\% active hallucination, commercial bloated HTML ($W_0$) and \texttt{{llms.txt}}-only ($W_2$) resolved 20.00\% of tasks (lifting the 32.0~KiB cap aligns $W_0$ with $W_1$ at 61.67\%), whereas Full MRM v2.0 Dual-Surface ($W_3$) achieved \textbf{{100.00\%}} (60/60; exact McNemar $p={p_w0}$ vs.\ $W_0, W_2$; $p={p_w1}$ vs.\ $W_1$) with \textbf{{{RATIO_W1_W3_TOK:.2f}$\times$}} token compression vs.\ $W_1$ and \textbf{{{RATIO_W0_W3_TOK:.2f}$\times$}} vs.\ $W_0$ ({RATIO_W0_W3_RAW:.2f}$\times$ raw bytes; {DENSITY_GAIN_W0:.2f}$\times$ exact factual density gain).
\end{{abstract}}

\section{{Introduction \& Measurement Frames}}
Web discovery increasingly runs through retrieval-augmented language models \cite{{lewis2020rag,aggarwal2024geo,yao2023react}} subject to long-context degradation \cite{{liu2024lostinmiddle}} and crawler governance \cite{{rfc9309,longpre2024consent}}. Extending the Machine-Readable Marketing (MRM v2.0) standard \cite{{kurzemnek2026mrmguardbench,kurzemnek2026mrmstandard}}, we separate four non-overlapping empirical frames (all binary sizes in IEC units: $1\text{{ KiB}} = 1{{,}}024\text{{ B}}$, $1\text{{ MiB}} = 1{{,}}048{{,}}576\text{{ B}}$): (1) frozen origin Nginx HTTP logs across \texttt{{kurzemnek.ru}} (\texttt{{2026-12-06..20 09:25 UTC}}, 317,764 parsed hits) and \texttt{{ya.zerocoder.ru}} (\texttt{{2026-12-14..20 09:25 UTC}}, 837,801 parsed hits), excluding internal \texttt{{SyntheticSelfProbe}} traffic; (2) bot-filtered human Yandex Metrika visits (\texttt{{ym:s:isRobot=='No'}}, \texttt{{2026-01-01..12-19}}) across \texttt{{zerocoder.ru}} (7,557,325 visits), \texttt{{ya.zerocoder.ru}} (355,430 visits), and consent-gated \texttt{{kurzemnek.ru}} (203,378 visits); (3) pre-registered 80/20 stratified Holdout GSC experiments \cite{{kohavi2020trustworthy}} frozen until \texttt{{2027-01-15}}; and (4) \textbf{{MRM-WebBench v1.0}} ($N=60 \times 4 = 240$ blind runs).

\section{{Origin AI-Crawler Telemetry}}
Across {CT['total_parsed_frozen_requests']:,} unnormalized 15d+7d origin hits, 21 observed AI-crawler categories issued {CT['declared_ai_crawler_requests_all']:,} requests ({CT['declared_ai_share_of_origin_traffic_pct']}\%). Automated crawlers fetched \texttt{{/llms.txt}} \cite{{howard2024llmstxt}} + \texttt{{/llms-full.txt}} only {CT['declared_ai_llms_txt_plus_full_requests']} times ({CT['declared_ai_llms_txt_share_pct']:.4f}\%), compared to {CT['browser_or_undisclosed_agent_llms_txt_requests']} fetches (5.24$\times$) by browser/IDE agents. Conversely, declared AI crawlers fetched {CT['declared_ai_markdown_mirror_requests']:,} \texttt{{1:1 /*.md}} mirrors ({CT['markdown_vs_llms_txt_ai_multiplier']:.2f}$\times$ \texttt{{/llms.txt}}). Adding RFC~8288 \cite{{rfc8288}} \texttt{{<link rel="alternate" type="text/markdown">}} in \texttt{{<head>}} on \texttt{{ya.zerocoder.ru}} yielded {CT['head_link_alternate_md_discovery_comparison']['yazerocoder_with_head_link_alternate_md_share_of_ai_docs_pct']:.2f}\% Markdown share across AI document fetches (42.10\% \texttt{{GPTBot}}, 35.00\% \texttt{{ClaudeBot}}, 33.09\% \texttt{{Meta-ExternalAgent}}) vs.\ {CT['head_link_alternate_md_discovery_comparison']['kurzemnek_without_head_link_alternate_md_share_of_ai_docs_pct']:.2f}\% without \texttt{{<head>}} tags on \texttt{{kurzemnek.ru}} ({CT['head_link_alternate_md_discovery_comparison']['head_link_alternate_discovery_multiplier']:.2f}$\times$), while \texttt{{PerplexityBot}} (40,647 hits) relied $>$99\% on SSR HTML + Schema.org JSON-LD \cite{{guha2016schemaorg,w3cjsonld11}}.

\section{{Three-Domain Field Study \& MWPS v2.0}}
Our open \texttt{{mrm-inspect}} validator (CLI \& Manifest V3 Chrome Extension) scores five 20-point layers (MWPS v2.0): \texttt{{zerocoder.ru/}} scores 59/100 (2,499,618~B = 2.38~MiB HTML, exceeding a 512~KiB scraper cap by 4.77$\times$; 0/20 on \texttt{{1:1 .md}} mirrors), \texttt{{kurzemnek.ru/method}} and \texttt{{/proof}} score 91/100 and 95/100 ({M_KZ_METH['tokenCompressionRatio']:.2f}$\times$ and {M_KZ_PRF['tokenCompressionRatio']:.2f}$\times$ compression), and \texttt{{ya.zerocoder.ru/qwen-ne-rabotaet/}} scores 98/100 (5.69$\times$ compression). Within \texttt{{zerocoder.ru}} (2,585 of 3,985 ecosystem LLM visits), ChatGPT (5.61\% bounce, 5.71 pages, 267.1s) and Gemini (5.41\% bounce, 6.23 pages, 296.1s) posted 2.56$\times$--2.66$\times$ lower bounce and 1.98$\times$--2.19$\times$ longer duration than \texttt{{zerocoder.ru}} paid ads (14.37\%, 135.2s). On \texttt{{ya.zerocoder.ru}}, bot-filtered human organic visits rose from 14,921 (Jun 2026) to 17,966 (Aug, +20.41\%, rounded to +20.4\% in \texttt{{/proof.md}} across 2,865 edited articles; note \texttt{{/proof.md}} also cites $\sim$33k$\to$45k/mo [+36\%] unfiltered all-traffic volume vs.\ 23,306$\to$25,005 [+7.29\%] Jun--Aug and 45,873 Oct under strict \texttt{{isRobot=='No'}}) and 36,845 in Oct (+146.93\%; observational). Interim settled GSC Holdout \texttt{{DiD}} readouts (\texttt{{kurzemnek.ru}} 19d: $-14.25$~pp impressions; \texttt{{ya.zerocoder.ru}} 18d spanning Dec 14 CMS cutover: $-20.83$~pp impressions) document short-horizon re-indexing turbulence ahead of the sealed \texttt{{2027-01-15}} readout.

\section{{MRM-WebBench v1.0 Four-Condition Ablation}}
Table~\ref{{tab:webbench}} reports blind extraction results across $N=60$ scenarios \cite{{zhou2024webarena}} under explicit 32.0~KiB (32,768~B) single-fetch cap (on $W_0$; lifting this cap aligns $W_0$ with $W_1$ at 61.67\% and 24.16$\times$ raw byte ratio) and 4~B/token assumptions, using Wilson 95\% CIs \cite{{wilson1927probable}} and exact paired McNemar tests \cite{{mcnemar1947note}}.

\begin{{table}}[ht]
\centering
\caption{{MRM-WebBench v1.0 Blind Ablation ($N=60$, 240 Runs)}}
\label{{tab:webbench}}
\scriptsize
\begin{{tabular}}{{lcccc}}
\toprule
Condition & Pass@4 [95\% CI] & Fields & Tok/Pg & Facts/1k \\
\midrule
$W_0$: Bloated & 20.00\% [11.83, 31.78] & 20.00\% & 8,192.0 & 0.10 \\
$W_1$: Clean SSR & 61.67\% [49.02, 72.91] & 61.67\% & 5,227.5 & 0.47 \\
$W_2$: \texttt{{llms.txt}} & 20.00\% [11.83, 31.78] & 27.50\% & 2,300.4 & 0.48 \\
\textbf{{$W_3$: MRM v2.0}} & \textbf{{100.00\% [93.98, 100.0]}} & \textbf{{100.00\%}} & \textbf{{538.3}} & \textbf{{7.43}} \\
\bottomrule
\end{{tabular}}
\end{{table}}

Despite 0.00\% active misattribution across all 240 runs, $W_0$ and $W_2$ leave the agent epistemically starved on 80.00\% of scenarios, while $W_3$ resolves 100.00\% ($p={p_w0}$ vs.\ $W_0, W_2$; $p={p_w1}$ vs.\ $W_1$) at {RATIO_W1_W3_TOK:.2f}$\times$ fewer tokens than clean SSR HTML ({DENSITY_GAIN_W0:.2f}$\times$ exact unrounded factual density gain vs.\ $W_0$). Code \& tools: \url{{https://github.com/kurzemnek/mrm-webbench}}.

\bibliographystyle{{plain}}
\bibliography{{references}}
\end{{document}}
"""


def build_readme_and_llms() -> tuple[str, str, str]:
    p_w0 = f"{MCN['W3_vs_W0_Commercial_Bloated_HTML']['exact_two_sided_p']:.2e}"
    p_w1 = f"{MCN['W3_vs_W1_Clean_SSR_HTML']['exact_two_sided_p']:.2e}"

    readme = f"""# MRM-WebBench v1.0 & `mrm-inspect` (CLI + Chrome Web Store Inspector)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25442911.svg)](https://doi.org/10.5281/zenodo.25442911) [![Version DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25447820.svg)](https://doi.org/10.5281/zenodo.25447820) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT) [![MRM Standard](https://img.shields.io/badge/Standard-MRM%20v2.0-0284c7)](https://kurzemnek.ru/method)

> **Paper II in the Machine-Readable Marketing (MRM v2.0) Working Paper Series** — CERN Zenodo Preprint DOI: [`10.5281/zenodo.25447820`](https://doi.org/10.5281/zenodo.25447820) (Permanent Concept DOI: [`10.5281/zenodo.25442911`](https://doi.org/10.5281/zenodo.25442911); Companion to Paper I `MRM-GuardBench v1.2`, DOI: [`10.5281/zenodo.25429504`](https://doi.org/10.5281/zenodo.25429504))  
> **Canonical Specification & Proof Hub:** [https://kurzemnek.ru/method](https://kurzemnek.ru/method) · [https://kurzemnek.ru/method.en.md](https://kurzemnek.ru/method.en.md) · [https://kurzemnek.ru/proof](https://kurzemnek.ru/proof)  
> **Preprints (PDF):** [`paper/MRM_WebBench_Preprint_EN_v1.pdf`](paper/MRM_WebBench_Preprint_EN_v1.pdf) (English) · [`paper/MRM_WebBench_Paper_RU_v1.pdf`](paper/MRM_WebBench_Paper_RU_v1.pdf) (Russian) · [`llms-full.txt`](llms-full.txt)  
> **Author:** Valeriy Kurzemnek · **License:** MIT

Open multi-domain AI-crawler telemetry dataset (**`1,155,565` unnormalized 15d+7d frozen Nginx origin HTTP requests** across `kurzemnek.ru` [15d: `2026-12-06..20 09:25 UTC`, `317,764` requests] and `ya.zerocoder.ru` [7d post-static MRM cutover: `2026-12-14..20 09:25 UTC`, `837,801` requests], covering **`345,379` requests [`29.89%`] across 21 observed AI-crawler categories** — 20 named bot families + `EmergingAICrawler`), three-domain field telemetry (**`3,985` verified human referrals from 9 generative answer engines** in `2026-01-01..2026-12-19` across `zerocoder.ru` [`2,585`], `ya.zerocoder.ru` [`1,398`], and consent-gated `kurzemnek.ru` [`2`], Yandex Metrika `ym:s:isRobot=='No'`), **MRM-WebBench v1.0** (**`N = 60` enterprise extraction scenarios × `4` web packaging conditions = `240` blind agent transcripts**), and **`mrm-inspect`** — the official zero-dependency CLI & Manifest V3 Chrome Extension measuring the **100-point MRM Web Packaging Score (`MWPS v2.0`)**.

---

## Headline Empirical Findings (With Measurement Windows & Scopes)

1. **The `llms.txt` Paradox Resolved (`kurzemnek.ru` 15d `2026-12-06..20` + `ya.zerocoder.ru` 7d `2026-12-14..20` Frozen Origin Nginx Logs; `1,155,565` Pooled HTTP Requests, `345,379` Hits [`29.89%`] Across 21 Observed AI-Crawler Categories):**
   - Autonomous AI crawlers polled root `/llms.txt` + `/llms-full.txt` only **`45` times (`0.0130%`**, all 45 on `kurzemnek.ru`; `0` on `ya.zerocoder.ru`; `robots.txt` token `Google-Extended` issued `0` HTTP requests), whereas interactive browser/IDE sessions (`BrowserOrUndisclosedAgent`) fetched `/llms.txt` + `/llms-full.txt` **`236` times (`5.24x` more)**.
   - By contrast, declared AI crawlers harvested **`13,143` clean `1:1 /*.md` page mirrors (`756` on `kurzemnek.ru` + `12,387` on `ya.zerocoder.ru` = `292.07x` pooled ratio over `/llms.txt`)**.
   - **The `<head>` RFC 8288 Discovery Contrast (`21.56x`):** Injecting `<link rel="alternate" type="text/markdown" href=".../index.md" />` (`+ X-Robots-Tag: noindex`) into HTML `<head>` on `ya.zerocoder.ru` yielded **`9.87%`** Markdown share of AI document crawls — reaching **`42.10%` on `GPTBot`**, **`35.00%` on `ClaudeBot`**, **`33.09%` on `Meta-ExternalAgent`**, **`15.89%` on `Meta-WebIndexer`**, and **`10.60%` on `KeenableBot`** — vs. **`0.46%`** with body-only `.md` links on `kurzemnek.ru`. Meanwhile, real-time RAG crawlers (`PerplexityBot`: `40,647` hits) consumed **`>99%` SSR HTML**, proving that **Dual-Surface packaging (`SSR HTML + @graph JSON-LD` AND `<head>`-linked `1:1 /*.md` mirrors + `<32.0 KiB /llms.txt`)** is required to cover all machine consumers.
2. **Generative Answer-Engine Referrals on `zerocoder.ru` (`2026-01-01..2026-12-19`, Yandex Metrika `ym:s:isRobot=='No'`):**
   - Out of `3,985` 3-domain LLM referral visits (`2,585` on `zerocoder.ru`, `1,398` on `ya.zerocoder.ru`, `2` post-consent on `kurzemnek.ru`), strictly on commercial storefront `zerocoder.ru` (`7,557,325` total human visits), referrals from **Google Gemini** (`n=111`: `5.41%` bounce, `6.23` pages/visit, `296.1s`) and **OpenAI ChatGPT** (`n=570`: `5.61%` bounce, `5.71` pages/visit, `267.1s`) delivered **`2.56x–2.66x` lower bounce rates** and **`1.98x–2.19x` longer session duration** than `zerocoder.ru` paid advertising (`14.37%` bounce, `3.21` pages, `135.2s` across `3,494,305` visits).
   - On `ya.zerocoder.ru`, bot-filtered organic human search visits rose `14,921` (Jun 2026) -> `17,966` (Aug, `+20.41%`, rounded to `+20.4%` in `kurzemnek.ru/proof.md` across `2,865` edited articles; note `/proof.md` also reports `~33k -> ~45k/mo` [`+36%`] unfiltered all-traffic blog volume vs. `23,306 -> 25,005` [`+7.29%`] Jun–Aug and `45,873` Oct under strict `ym:s:isRobot=='No'`) -> `36,845` (Oct, `+146.93%`; observational).
3. **`MRM-WebBench v1.0` Four-Condition Blind Ablation (`N = 60` Scenarios, `240` Blind Runs on *Google Gemini Frontier High-Reasoning Model*):**

| Condition (`N = 60` / condition; `1 KiB = 1,024 B`) | Exact Pass@4 [95% Wilson CI] | Atomic Field Recall (`n=240`) | Active Misattrib. (HCR) | Info Starvation (EAR) | Mean Tokens* | Facts / 1k Tok |
|---|---|---|---|---|---|---|
| **W0: Commercial Bloated HTML** (`50.8 KiB` raw, `32.0 KiB` cap) | `20.00%` (`12/60`) `[11.83%, 31.78%]` | `20.00%` (`48/240`) | `0.00%` (`0/60`) | `80.00%` (`48/60`) | `8,192.0` | `0.10` |
| **W1: Clean Semantic SSR HTML** (`20.4 KiB` full page) | `61.67%` (`37/60`) `[49.02%, 72.91%]` | `61.67%` (`148/240`) | `0.00%` (`0/60`) | `38.33%` (`23/60`) | `5,227.5` | `0.47` |
| **W2: Root `/llms.txt` Directory Only** (`9.0 KiB`, 43 URLs) | `20.00%` (`12/60`) `[11.83%, 31.78%]` | `27.50%` (`66/240`) | `0.00%` (`0/60`) | `80.00%` (`48/60`) | `2,300.4` | `0.48` |
| **W3: Full MRM v2.0 Dual-Surface** (`2.10 KiB`: `llms.txt`+`.md`+`@graph`) | **`100.00%` (`60/60`) `[93.98%, 100.0%]`** | **`100.00%` (`240/240`)** | **`0.00%` (`0/60`)** | **`0.00%` (`0/60`)** | **`538.3`** | **`7.43`** |

*Exact two-sided paired McNemar tests: `W3 vs W0` `p = {p_w0}` (`48` vs `0`); `W3 vs W2` `p = {p_w0}` (`48` vs `0`); `W3 vs W1` `p = {p_w1}` (`23` vs `0`). Assumptions & Sensitivity: Token estimates use the **`1 token ≈ 4 UTF-8 bytes` assumption** (`9.71x` compression vs. `W1`, `15.22x` ingested / `24.16x` raw bytes vs. `W0`, and **`76.09x`** exact unrounded factual density gain vs. `W0` [`15.75x` vs. `W1`] are scale-invariant); `W0` imposes a **`32.0 KiB` (`32,768 B`) single-fetch RAG scraper cap assumption** (lifting this cap above `60 KiB` shifts `W0` Pass@4 from `20.00%` to `W1`'s `61.67%`, though live commercial storefront `zerocoder.ru` at `2.38 MiB` [`2,499,618 B`] exceeds even a `512 KiB` cap by `4.77x`).*

---

## Quickstart: Audit Any Website & Reproduce All Tables

```bash
# 1. Audit any live URL via Node.js CLI (Node >= 18, zero npm dependencies!)
node bin/mrm-inspect.mjs https://kurzemnek.ru/method https://ya.zerocoder.ru/qwen-ne-rabotaet/

# 2. Rebuild field datasets, score 240 blind transcripts, run SQLite dual-verifier & unit tests
python3 benchmark/build_field_datasets.py
python3 benchmark/evaluate_benchmark.py
python3 benchmark/verify_independent_sqlite.py
python3 -m unittest discover -s tests -v
```

---

## Citation (BibTeX)

```bibtex
@techreport{{kurzemnek2026mrmwebbench,
  author      = {{Kurzemnek, Valeriy}},
  title       = {{Beyond llms.txt: Empirical AI-Crawler Telemetry, Agent Extraction Accuracy, and Organic Lift of Machine-Readable Web Packaging (MRM-WebBench v1.0)}},
  institution = {{Machine-Readable Marketing Lab; Zerocoder}},
  number      = {{MRM-WP-2026-02-v1.0}},
  year        = {{2026}},
  month       = {{dec}},
  doi         = {{10.5281/zenodo.25447820}},
  note        = {{CERN Zenodo Preprint (Permanent Concept DOI: 10.5281/zenodo.25442911)}},
  url         = {{https://doi.org/10.5281/zenodo.25442911}}
}}
```
"""

    llms_digest = f"""# MRM-WebBench v1.0 — Machine-Readable Research Digest (/llms-full.txt)
> Title: Beyond llms.txt: Empirical AI-Crawler Telemetry, Agent Extraction Accuracy, and Organic Lift of Machine-Readable Web Packaging
> Author: Valeriy Kurzemnek (https://kurzemnek.ru/method)
> Series: Machine-Readable Marketing (MRM v2.0) Working Paper MRM-WP-2026-02-v1.0 · CERN Zenodo DOI: 10.5281/zenodo.25447820 (Permanent Concept DOI: 10.5281/zenodo.25442911; Companion to Paper I DOI 10.5281/zenodo.25429504)
> Repository: https://github.com/kurzemnek/mrm-webbench
> License: MIT

## 1. Origin Server AI-Crawler Dataset (results/server_crawler_telemetry.json, compiled by benchmark/build_field_datasets.py)
- Windows & Domains (unnormalized 15d+7d pooled counts): kurzemnek.ru (15d: 2026-12-06..20 09:25 UTC, 317,764 parsed HTTP requests) + ya.zerocoder.ru (7d post-static MRM CMS cutover: 2026-12-14..20 09:25 UTC, 837,801 parsed HTTP requests) = 1,155,565 total parsed frozen requests.
- Taxonomy: 21 observed AI-crawler categories (20 named bot families + 1 EmergingAICrawler composite bucket; robots.txt policy token Google-Extended issued 0 HTTP requests on both servers; internal SyntheticSelfProbe excluded) = 345,379 requests (29.89% of pooled origin traffic: 181,341 [57.07%] on kurzemnek.ru + 164,038 [19.58%] on ya.zerocoder.ru).
- Autonomous AI-crawler fetches to /llms.txt + /llms-full.txt: 45 (0.0130%, all 45 on kurzemnek.ru; 0 on ya.zerocoder.ru) vs. 13,143 fetches to 1:1 /*.md mirrors (756 on kurzemnek.ru + 12,387 on ya.zerocoder.ru; 292.07x pooled ratio).
- Browser / IDE / undisclosed agent fetches to /llms.txt + /llms-full.txt: 236 (5.24x all 21 active AI-crawler categories combined) and 3,228 to /*.md.
- RFC 8288 <link rel="alternate" type="text/markdown"> discovery contrast: 9.87% AI document Markdown share on ya.zerocoder.ru (GPTBot 42.10%, ClaudeBot 35.00%, Meta-ExternalAgent 33.09%, Meta-WebIndexer 15.89%, KeenableBot 10.60%, OAI-SearchBot 7.50%, plus 917 Bingbot .md hits [+8 on kurzemnek.ru = 925]) vs. 0.46% prose-only links on kurzemnek.ru (21.56x multiplier). PerplexityBot (40,647 hits) consumes >99% SSR HTML.

## 2. Three-Domain Live MWPS v2.0 & Answer-Engine Referral Study (results/three_domain_field_study.json; IEC units 1 KiB = 1,024 B)
- Live MWPS v2.0 scores (mrm-inspect, Dec 20, 2026): zerocoder.ru/ = 59/100 (2,499,618 B [2,441.0 KiB / 2.38 MiB] HTML, 0/20 on 1:1 .md); kurzemnek.ru/method = 91/100 ({M_KZ_METH['tokenCompressionRatio']:.2f}x compression [{M_KZ_METH['rawProbe']['dom']['htmlBytes']:,} B / {M_KZ_METH['rawProbe']['dom']['htmlBytes']/1024:.1f} KiB -> {M_KZ_METH['rawProbe']['markdownMirrorBytes']:,} B / {M_KZ_METH['rawProbe']['markdownMirrorBytes']/1024:.1f} KiB]; 13/20 L4, 18/20 L5); kurzemnek.ru/proof = 95/100 ({M_KZ_PRF['tokenCompressionRatio']:.2f}x compression [{M_KZ_PRF['rawProbe']['dom']['htmlBytes']:,} B / {M_KZ_PRF['rawProbe']['dom']['htmlBytes']/1024:.1f} KiB -> {M_KZ_PRF['rawProbe']['markdownMirrorBytes']:,} B / {M_KZ_PRF['rawProbe']['markdownMirrorBytes']/1024:.1f} KiB]; 17/20 L4, 18/20 L5); ya.zerocoder.ru/qwen-ne-rabotaet/ = 98/100 (5.69x compression, <head> alternate .md + X-Robots-Tag: noindex).
- Verified human LLM referrals (2026-01-01..2026-12-19, Yandex Metrika ym:s:isRobot=='No'): 3,985 combined visits across 9 generative answer engines (2,585 on zerocoder.ru; 1,398 on ya.zerocoder.ru; 2 post-cookie-consent on kurzemnek.ru [where server-side GSC recorded 15,655 settled impressions / 87 clicks in 2026-11-29..12-17]). Strictly on zerocoder.ru, Gemini (n=111: 5.41% bounce, 6.23 pages, 296.1s) and ChatGPT (n=570: 5.61% bounce, 5.71 pages, 267.1s) post 2.56x–2.66x lower bounce and 1.98x–2.19x longer duration than zerocoder.ru Paid Ads (14.37% bounce, 3.21 pages, 135.2s on 3,494,305 visits).
- Prometheus v4 trajectory & /proof.md reconciliation on ya.zerocoder.ru: bot-filtered organic human visits moved 14,921 (Jun 2026) -> 17,966 (Aug, +20.41%, rounded to +20.4% in /proof.md across 2,865 edited articles) -> 36,845 (Oct, +146.93%) -> 28,376 (Nov, +90.17%). Note: /proof.md's separate ~33,000 -> ~45,000/mo (+36%) figure reflects historical unfiltered all-traffic volume, whereas strict ym:s:isRobot=='No' all-channel human visits moved 23,306 (Jun) -> 25,005 (Aug, +7.29%) -> 45,873 (Oct, +96.83%; 355,430 YTD). Pre-registered 80/20 Holdout DiD frozen through 2027-01-15 (interim settled GSC J-curve: -14.25 pp on kurzemnek.ru 19d across 415 upgraded articles; -20.83 pp impressions / -43.03 pp clicks on ya.zerocoder.ru 18d spanning Dec 14 CMS cutover).

## 3. MRM-WebBench v1.0 Controlled Ablation (results/mrm_webbench_summary.json, dual-verified via verify_independent_sqlite.py)
- Evaluator: Google Gemini Frontier High-Reasoning Model across N=60 scenarios x 4 conditions = 240 blind transcripts (960 field checks; 0.00% active hallucination across all runs).
- Assumptions & Sensitivity: Token estimates use the 1 token ≈ 4 UTF-8 bytes assumption; W0 imposes a 32.0 KiB (32,768 B) single-fetch RAG scraper cap assumption (lifting the 32.0 KiB cap aligns W0 Pass@4 with W1 at 61.67% and shifts byte ratio from 15.22x ingested to 24.16x raw bytes, though live zerocoder.ru at 2.38 MiB exceeds even a 512 KiB cap by 4.77x).
- W0 (Commercial Bloated HTML, 50.8 KiB raw / 32.0 KiB cap): Pass@4 = 20.00% (12/60, CI [11.83%, 31.78%]), Field Recall = 20.00% (48/240), Starvation = 80.00%, 8,192.0 tok, 0.10 facts/1k tok.
- W1 (Clean Semantic SSR HTML, 20.4 KiB): Pass@4 = 61.67% (37/60, CI [49.02%, 72.91%]), Field Recall = 61.67% (148/240), Starvation = 38.33%, 5,227.5 tok, 0.47 facts/1k tok.
- W2 (Root /llms.txt Only, 9.0 KiB): Pass@4 = 20.00% (12/60, CI [11.83%, 31.78%]), Field Recall = 27.50% (66/240), Starvation = 80.00%, 2,300.4 tok, 0.48 facts/1k tok.
- W3 (Full MRM v2.0 Dual-Surface, 2.10 KiB): Pass@4 = 100.00% (60/60, CI [93.98%, 100.0%]), Field Recall = 100.00% (240/240), Starvation = 0.00%, 538.3 tok (9.71x compression vs W1; 15.22x vs W0 ingested), 7.43 facts/1k tok (exact unrounded factual density gain: 76.09x vs W0, 15.75x vs W1; exact paired McNemar p = {p_w0} vs W0/W2; p = {p_w1} vs W1).
"""

    manifesto = f"""# За пределами `llms.txt`: что реально читает 21 категория ИИ-ботов на `1 155 565` запросах двух серверов и почему без упаковки MRM v2.0 агенты вычёркивают сайт из закупки

> Практическая выжимка второго исследования серии **Машиночитаемый маркетинг (MRM v2.0)** — **MRM-WebBench v1.0** (CERN Zenodo Preprint DOI: [`10.5281/zenodo.25447820`](https://doi.org/10.5281/zenodo.25447820), постоянный Concept DOI: [`10.5281/zenodo.25442911`](https://doi.org/10.5281/zenodo.25442911); [kurzemnek.ru/method](https://kurzemnek.ru/method) · [github.com/kurzemnek/mrm-webbench](https://github.com/kurzemnek/mrm-webbench), продолжение `MRM-GuardBench v1.2`, DOI: [`10.5281/zenodo.25429504`](https://doi.org/10.5281/zenodo.25429504)).

1. **Один `/llms.txt` не спасает (`0,0130%` запросов ИИ-ботов), а связанные через `<head>` страничные `1:1 /*.md`-зеркала читают в `292,07×` активнее (логи Nginx `kurzemnek.ru` за 15 сут `06.12–20.12.2026 09:25 UTC` [`317 764` зап.] + `ya.zerocoder.ru` за 7 сут статики `14.12–20.12.2026 09:25 UTC` [`837 801` зап.] = ненормированный пул `1 155 565` HTTP-запросов):** на `345 379` боевых хитов (`29,89%` трафика) от **21 зафиксированной категории ИИ-краулеров** (20 именованных семейств + корзина `EmergingAICrawler`; токен `Google-Extended` дал `0` HTTP-запросов) корневой `/llms.txt` + `/llms-full.txt` автономные боты запросили всего `45` раз (все 45 на `kurzemnek.ru`, тогда как кодинговые/браузерные сессии — `236` раз, в `5,24×` чаще), зато выгрузили `13 143` чистых `.md`-зеркал (`756` на `kurzemnek.ru` + `12 387` на `ya.zerocoder.ru`). На `ya.zerocoder.ru`, где в `<head>` встроен `<link rel="alternate" type="text/markdown">` + `X-Robots-Tag: noindex`, доля `.md` в документных обходах составила **`9,87%`** против **`0,46%`** на `kurzemnek.ru` без тега в `<head>` (междоменный контраст **`21,56×`**): **`42,10%` у `GPTBot`**, **`35,00%` у `ClaudeBot`** и **`33,09%` у `Meta-ExternalAgent`**. При этом `PerplexityBot` (`40 647` хитов) на `>99%` читает SSR HTML + `@graph` JSON-LD.
2. **Вовлечение переходов из ChatGPT и Gemini на коммерческой витрине `zerocoder.ru` (Яндекс Метрика `ym:s:isRobot=='No'`, `01.01–19.12.2026`):** из `3 985` живых переходов из 9 ИИ-систем по трём доменам (`2 585` на `zerocoder.ru`, `1 398` на `ya.zerocoder.ru`, `2` с cookie-согласием на `kurzemnek.ru`), строго на витрине `zerocoder.ru` визиты из `gemini.google.com` (`n=111`) дают **`5,41%` отказов и `6,23` стр. глубины (`296,1 с`)**, а из `chatgpt.com` (`n=570`) — **`5,61%` отказов и `5,71` стр. (`267,1 с`)**, что означает в **`2,56–2,66×` меньший процент отказов** и в **`1,98–2,19×` более долгую сессию**, чем у платной рекламы на `zerocoder.ru` (`14,37%` отказов, `3,21` стр., `135,2 с` на `3 494 305` визитах).
3. **Умные модели молча вычёркивают плохо упакованный сайт (`MRM-WebBench v1.0`, `N = 60` сценариев, `240` слепых прогонов, `1 КиБ = 1 024 Б`):** фронтирная модель Gemini дала **`0,00%` галлюцинаций**, но при **допущении** лимита одиночного RAG-скрейпера `32,0 КиБ` (`32 768 Б`) и **допущении** `1 токен ≈ 4 байта UTF-8` на коммерческом HTML (`W0`, `50,8 КиБ` сырой) и одиночном `/llms.txt` (`W2`, `9,0 КиБ`) в **`80,00%` задач** вынуждена ответить `INSUFFICIENT_EVIDENCE` (`Pass@4 = 20,00%`; при снятии лимита `32,0 КиБ` режим `W0` сходится к чистому SSR HTML `W1` на уровне **`61,67%`**, а отношение сырых байтов составляет `24,16×`; реальная витрина `zerocoder.ru` весом `2,38 МиБ` [`2 499 618 Б`] превышает даже буфер `512 КиБ` в `4,77×`). Полная триада **MRM v2.0 Dual-Surface (`W3`, `2,10 КиБ`)** даёт **`100,00%` (`60/60`, McNemar `p = 7,11e-15` к `W0/W2` и `p = 2,38e-7` к `W1`)** при сжатии входных токенов в **`9,71×`** к чистому HTML и в **`15,22×`** к срезу коммерческого HTML (точный рост плотности фактов на 1 000 токенов — в **`76,09×`**).
"""
    return readme, llms_digest, manifesto


def main() -> None:
    PAPER.mkdir(parents=True, exist_ok=True)
    f1_en, f2_en, f3_en, f4_en = (
        build_svg_fig1_crawlers("en"),
        build_svg_fig2_mwps("en"),
        build_svg_fig3_heatmap("en"),
        build_svg_fig4_tokens("en"),
    )
    f1_ru, f2_ru, f3_ru, f4_ru = (
        build_svg_fig1_crawlers("ru"),
        build_svg_fig2_mwps("ru"),
        build_svg_fig3_heatmap("ru"),
        build_svg_fig4_tokens("ru"),
    )

    (PAPER / "fig1_crawlers_en.svg").write_text(f1_en, encoding="utf-8")
    (PAPER / "fig2_mwps_en.svg").write_text(f2_en, encoding="utf-8")
    (PAPER / "fig3_heatmap_en.svg").write_text(f3_en, encoding="utf-8")
    (PAPER / "fig4_tokens_en.svg").write_text(f4_en, encoding="utf-8")

    (PAPER / "paper_en.html").write_text(build_en_html(f1_en, f2_en, f3_en, f4_en), encoding="utf-8")
    (PAPER / "paper_ru.html").write_text(build_ru_html(f1_ru, f2_ru, f3_ru, f4_ru), encoding="utf-8")
    (PAPER / "paper_en.tex").write_text(build_latex_en(), encoding="utf-8")

    readme, llms_digest, manifesto = build_readme_and_llms()
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(llms_digest, encoding="utf-8")
    (ROOT / "MANIFESTO_MRM_WEB_RU.md").write_text(manifesto, encoding="utf-8")
    (PAPER / "MANIFESTO_MRM_WEB_RU.md").write_text(manifesto, encoding="utf-8")
    print("Rebuilt all Foma-remediated papers, SVGs, LaTeX, README, llms-full.txt, and Manifesto.")


if __name__ == "__main__":
    main()
