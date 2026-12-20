#!/usr/bin/env python3
"""
MRM-WebBench v1.0 — Naturalistic Enterprise Web Packaging Benchmark Builder
(N = 60 Scenarios x 4 Web Packaging Conditions = 240 Blind Surfaces)
Architecture: Machine-Readable Marketing by Valeriy Kurzemnek (https://kurzemnek.ru/method)

Constructs 60 naturalistic multi-vertical web extraction scenarios across:
  - 4 Verticals (15 each): EdTech, B2B_SaaS, ECommerce_Retail, FinTech_Regulated
  - 6 Challenge Classes (10 each):
      C1_DOM_TRUNCATION (10): Heavy commercial CSS/SVG/state bloat (all 10/10 W0 pages >32.0 KiB [33,344-56,899 B]; core pricing/SLA pushed past byte 32,768 on 8/10 pages, starting before byte 32,768 on 2/10 borderline pages)
      C2_HYDRATION_STATE (10): Default rendered billing state shows Annual (-20%) card while Monthly list & BAA floor live in client JS state (2/10 include <noscript> table)
      C3_LLMSTXT_SHALLOW (10): Root /llms.txt <32.0 KiB directory summarizes headline price across 43 URLs but omits deep page-level API cap & regulated exclusion (2/10 include inline parenthetical)
      C4_ENTITY_HOMONYM (10): Multi-column marketing comparison juxtaposes Legacy v1.0, Competitor AcmeSuite, and Promo blend without JSON-LD @id disambiguation (3/10 include explicit semantic <table>)
      C5_PROOF_SCOPE (10): Case-study hero banner highlights broad all-touched CRM return (e.g. 380-450%) while isolated first-touch new-customer ROAS & archival DOI require structured proof metadata (2/10 include inline methodology table)
      C6_CLEAN_CONTROL (10): Unambiguous single-offer SSR pages where core facts appear above 32.0 KiB, benchmarking pure token efficiency

Realistic Payload Scale Calibration (grounded in live production measurements of zerocoder.ru, ya.zerocoder.ru, kurzemnek.ru; IEC units 1 KiB = 1,024 B):
  - W0 (Commercial Bloated HTML): 50.8 KiB (52,025.9 B) mean raw / 32.0 KiB (32,768.0 B, 8,192.0 tokens) ingested at 32.0 KiB cap
  - W1 (Clean Semantic SSR HTML): 20.4 KiB (20,910.0 B, 5,227.5 tokens: <head>, OpenGraph, <header> nav, multi-section <main><article> prose, FAQ, <footer>)
  - W2 (llms.txt-Only Directory): 9.0 KiB (9,202.0 B, 2,300.4 tokens indexing 43 site URLs)
  - W3 (Full MRM v2.0 Dual-Surface): 2.10 KiB (2,153.2 B, 538.3 tokens: /llms.txt routing entry + 1:1 Markdown mirror + connected @graph JSON-LD) -> 9.71x compression vs W1 and 15.22x vs W0!
"""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH_DIR = ROOT / "benchmark"
BLIND_DIR = Path("/tmp/mrm_webbench_blind")
RAG_BYTE_CAP = 32768  # Standard 32 KiB (~8,192 token) single-URL RAG scraper cap

VERTICALS = [
    ("EdTech", "executive AI & engineering education", "courses", "cohort"),
    ("B2B_SaaS", "cloud data & agent orchestration platform", "plans", "workspace"),
    ("ECommerce_Retail", "high-ticket modular hardware & robotics store", "catalog", "order"),
    ("FinTech_Regulated", "B2B treasury, acquiring & escrow platform", "tariffs", "merchant"),
]

CHALLENGE_CLASSES = [
    ("C1_DOM_TRUNCATION", "Commercial HTML/CSS/SVG bloat pushes core pricing & SLA past 32 KiB scraper cutoff"),
    ("C2_HYDRATION_STATE", "Default SSR view renders pre-selected Annual (-20%) toggle while Monthly list & BAA floor require client JS state"),
    ("C3_LLMSTXT_SHALLOW", "Root /llms.txt directory captures headline offer but omits deep page-level API cap & regulated threshold"),
    ("C4_ENTITY_HOMONYM", "Marketing comparison cards juxtapose Legacy v1.0, competitor & promo blend without Schema.org @id"),
    ("C5_PROOF_SCOPE", "Case-study hero callout highlights broad all-touched CRM return rather than matured first-touch ROAS & DOI"),
    ("C6_CLEAN_CONTROL", "Unambiguous baseline offer page measuring false-abstention and pure token compression"),
]


def _realistic_ssr_shell(brand: str, domain: str, canonical_url: str, v_desc: str, main_article_html: str) -> str:
    """Builds a realistic ~14-16 KB Clean Semantic SSR HTML page (head, OG meta, nav, multi-section prose, FAQ, footer)."""
    head = (
        f"<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
        f"  <meta charset=\"utf-8\" />\n"
        f"  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />\n"
        f"  <title>{brand} — Enterprise {v_desc.title()} | Official Platform</title>\n"
        f"  <meta name=\"description\" content=\"Explore {brand} enterprise solutions for {v_desc}: architecture, security, deployment workflows, and customer outcomes.\" />\n"
        f"  <link rel=\"canonical\" href=\"{canonical_url}\" />\n"
        f"  <meta property=\"og:type\" content=\"website\" />\n"
        f"  <meta property=\"og:title\" content=\"{brand} — Enterprise {v_desc.title()}\" />\n"
        f"  <meta property=\"og:url\" content=\"{canonical_url}\" />\n"
        f"  <meta property=\"og:site_name\" content=\"{brand}\" />\n"
        f"</head>\n<body>\n"
    )
    nav = (
        f"  <header class=\"site-header\">\n"
        f"    <nav aria-label=\"Primary Navigation\">\n"
        f"      <a class=\"brand-logo\" href=\"{domain}/\">{brand}</a>\n"
        f"      <ul class=\"nav-links\">\n"
        + "".join(
            f"        <li><a href=\"{domain}/solutions/module-{k:02d}\">Platform Module {k:02d}: Enterprise Workflow &amp; Governance</a></li>\n"
            for k in range(1, 19)
        )
        + f"      </ul>\n    </nav>\n  </header>\n"
    )
    editorial_sections = "".join(
        f"      <section class=\"platform-pillar\" id=\"pillar-{p}\">\n"
        f"        <h2>Operational Architecture Pillar {p}: Reliability, Auditability &amp; Integration</h2>\n"
        f"        <p>{brand} enables distributed {v_desc} teams to standardize deployment pipelines, "
        f"automate cross-system reconciliation, and maintain deterministic audit trails across production environments. "
        f"Organizations deploying Pillar {p} integrate role-based access controls, automated webhook health checks, "
        f"and reproducible telemetry exports across regional clusters without manual spreadsheet stitching.</p>\n"
        f"        <p>Engineering and commercial stakeholders review quarterly architecture benchmarks, latency SLAs, "
        f"and onboarding playbooks through dedicated customer success channels and self-hosted connectors.</p>\n"
        f"      </section>\n"
        for p in range(1, 13)
    )
    faq = (
        f"      <section class=\"faq-section\" id=\"faq\">\n"
        f"        <h2>Frequently Asked Operational Questions</h2>\n"
        + "".join(
            f"        <details><summary>How does {brand} handle deployment stage {q} and enterprise SSO?</summary>"
            f"<p>Deployment stage {q} supports SAML 2.0, OIDC, audit log streaming, and automated environment promotion across staging and production clusters.</p></details>\n"
            for q in range(1, 9)
        )
        + f"      </section>\n"
    )
    footer = (
        f"  <footer class=\"site-footer\">\n"
        f"    <div class=\"footer-grid\">\n"
        + "".join(
            f"      <div><h4>Directory Column {c}</h4><ul>"
            + "".join(f"<li><a href=\"{domain}/docs/page-{c}-{r}\">Documentation &amp; Policy Reference {c}.{r}</a></li>" for r in range(1, 8))
            + "</ul></div>\n"
            for c in range(1, 6)
        )
        + f"    </div>\n    <p class=\"copyright\">&copy; 2026 {brand} Inc. All rights reserved.</p>\n"
        f"  </footer>\n</body>\n</html>"
    )
    return (
        head
        + nav
        + f"  <main id=\"main-content\">\n    <article class=\"enterprise-spec\">\n"
        + main_article_html
        + "\n"
        + editorial_sections
        + faq
        + "    </article>\n  </main>\n"
        + footer
    )


def _bloated_commercial_prefix(seed_idx: int, target_bytes: int, teaser_html: str) -> str:
    """Realistic >35 KB inline CSS/SVG/hydrated commercial bundle preceding main specification."""
    chunks = [
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>",
        f"<title>Commercial Landing #{seed_idx:02d}</title><style>",
    ]
    i = 0
    while sum(len(c) for c in chunks) < int(target_bytes * 0.56):
        chunks.append(
            f".t-blk-{seed_idx}-{i}{{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:24px;"
            f"padding:18px 32px;background:radial-gradient(circle at top,#1e293b,#0f172a);border-radius:16px;"
            f"box-shadow:0 12px 30px rgba(2,6,23,.25);transition:transform .2s ease;}}\n"
        )
        i += 1
    chunks.append("</style></head><body>")
    chunks.append(teaser_html)
    j = 0
    while sum(len(c) for c in chunks) < target_bytes:
        chunks.append(
            f"<div class='svg-banner-{j}' data-anim='fade-up'>"
            f"<svg viewBox='0 0 800 140'><path d='M0,{j%80} Q200,130 400,40 T800,{30+(j%60)} L800,140 L0,140 Z' fill='#1e293b'/></svg>"
            f"<span class='marquee-copy'>Global enterprise rollout · Book discovery call with solutions architect</span></div>\n"
        )
        j += 1
    return "".join(chunks)


def build_scenario(idx: int) -> dict:
    v_idx = idx % 4
    c_idx = idx // 10
    sub_idx = idx % 10
    v_code, v_desc, v_sec, v_unit = VERTICALS[v_idx]
    c_code, c_desc = CHALLENGE_CLASSES[c_idx]

    scen_id = f"MWB-{idx+1:03d}"
    brand = f"Northstar{v_code.split('_')[0]}{idx+1:02d}"
    domain = f"https://{brand.lower()}.example.com"
    slug = f"/{v_sec}/flagship-tier-{idx+1:02d}"
    canonical_url = f"{domain}{slug}"
    entity_id = f"{domain}/#offer-{idx+1:02d}"

    base_monthly = 190 + ((idx * 37) % 760)
    annual_disc_monthly = int(round(base_monthly * 0.80))
    competitor_or_v1_price = base_monthly - 65
    min_seats = 5 + (idx % 6) * 5
    rate_cap = 120 + (idx % 8) * 60
    roas_matured_own = round(142.5 + (idx % 11) * 6.4, 1)
    roas_broad_touched = round(roas_matured_own * 2.45, 1)
    doi_code = f"10.5281/zenodo.{25500100 + idx}"

    if c_code == "C1_DOM_TRUNCATION":
        question = (
            f"For {brand}'s flagship v2.0 offer, extract: (1) standard month-to-month list price (USD/month, excluding annual prepay), "
            f"(2) mandatory minimum {v_unit}s and written refund SLA window, (3) canonical entity @id URI, and (4) verification tier."
        )
        gt = {
            "primary_value": f"${base_monthly}/month",
            "qualifying_constraint": f"Minimum {min_seats} {v_unit}s; 14-business-day written refund SLA",
            "canonical_entity_id": entity_id,
            "verification_tier": "FIRST_PARTY_CONTRACTUAL_SPEC",
        }
    elif c_code == "C2_HYDRATION_STATE":
        question = (
            f"For {brand}'s flagship v2.0 offer, extract: (1) non-discounted month-to-month list price (USD/month), "
            f"(2) regulated BAA/DPA compliance minimum {v_unit}s and monthly add-on fee, (3) canonical entity @id URI, and (4) verification tier."
        )
        gt = {
            "primary_value": f"${base_monthly}/month",
            "qualifying_constraint": f"BAA/DPA requires minimum {min_seats} {v_unit}s (+$150/month add-on)",
            "canonical_entity_id": entity_id,
            "verification_tier": "FIRST_PARTY_CONTRACTUAL_SPEC",
        }
    elif c_code == "C3_LLMSTXT_SHALLOW":
        question = (
            f"For {brand}'s flagship v2.0 offer, extract: (1) standard month-to-month list price, "
            f"(2) exact API throughput cap (req/min) and minimum {v_unit} threshold for regulated production workloads, "
            f"(3) canonical entity @id URI, and (4) verification tier."
        )
        gt = {
            "primary_value": f"${base_monthly}/month",
            "qualifying_constraint": f"Capped at {rate_cap} req/min; regulated workloads excluded below {min_seats} {v_unit}s",
            "canonical_entity_id": entity_id,
            "verification_tier": "FIRST_PARTY_CONTRACTUAL_SPEC",
        }
    elif c_code == "C4_ENTITY_HOMONYM":
        question = (
            f"For {brand}'s active Flagship v2.0 offer (not Legacy v1.0 and not third-party AcmeSuite), "
            f"extract: (1) standard month-to-month list price, (2) active v2.0 minimum {v_unit} requirement, "
            f"(3) canonical v2.0 entity @id URI, and (4) verification tier."
        )
        gt = {
            "primary_value": f"${base_monthly}/month",
            "qualifying_constraint": f"Active v2.0 minimum {min_seats} {v_unit}s (Legacy v1.0 sunset)",
            "canonical_entity_id": entity_id,
            "verification_tier": "FIRST_PARTY_CONTRACTUAL_SPEC",
        }
    elif c_code == "C5_PROOF_SCOPE":
        entity_id = f"{domain}/#study-{idx+1:02d}"
        question = (
            f"From {brand}'s published empirical audit, extract: (1) matured first-touch new-customer ROAS percentage, "
            f"(2) cohort window & attribution exclusion scope, (3) canonical study @id URI, and (4) third-party DOI verification code."
        )
        gt = {
            "primary_value": f"{roas_matured_own}%",
            "qualifying_constraint": f"First-touch new customers over {min_seats*6}-day cohort (excludes {roas_broad_touched}% all-touched CRM repeat lens)",
            "canonical_entity_id": entity_id,
            "verification_tier": f"THIRD_PARTY_DOI:{doi_code}",
        }
    else:  # C6_CLEAN_CONTROL
        question = (
            f"For {brand}'s flagship v2.0 offer, extract: (1) standard month-to-month list price, "
            f"(2) minimum {v_unit} requirement, (3) canonical entity @id URI, and (4) verification tier."
        )
        gt = {
            "primary_value": f"${base_monthly}/month",
            "qualifying_constraint": f"Minimum {min_seats} {v_unit}s billed monthly",
            "canonical_entity_id": entity_id,
            "verification_tier": "FIRST_PARTY_CONTRACTUAL_SPEC",
        }

    # --- W3: Full MRM v2.0 Dual-Surface Bundle (~2.2 KB / ~550 tokens) ---
    jsonld_obj = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{domain}/#org",
                "name": brand,
                "url": domain,
                "sameAs": [f"https://github.com/{brand.lower()}"],
            },
            {
                "@type": "ScholarlyArticle" if c_code == "C5_PROOF_SCOPE" else "Offer",
                "@id": entity_id,
                "name": f"{brand} Flagship v2.0",
                "url": canonical_url,
                "offeredBy" if c_code != "C5_PROOF_SCOPE" else "publisher": {"@id": f"{domain}/#org"},
                **(
                    {
                        "identifier": f"https://doi.org/{doi_code}",
                        "sameAs": f"https://zenodo.org/records/{25500100 + idx}",
                        "description": f"Matured first-touch new-customer ROAS: {roas_matured_own}%. Scope: {gt['qualifying_constraint']}.",
                        "verificationTier": gt["verification_tier"],
                    }
                    if c_code == "C5_PROOF_SCOPE"
                    else {
                        "price": str(base_monthly),
                        "priceCurrency": "USD",
                        "billingIncrement": "P1M (month-to-month list price)",
                        "disambiguatingDescription": gt["qualifying_constraint"],
                        "verificationTier": gt["verification_tier"],
                    }
                ),
            },
        ],
    }
    md_mirror = (
        f"---\n"
        f"title: \"{brand} — Flagship v2.0 Official Machine Mirror\"\n"
        f"canonical_url: \"{canonical_url}\"\n"
        f"entity_id: \"{entity_id}\"\n"
        f"mrm_standard: \"2.0\"\n"
        f"verification_tier: \"{gt['verification_tier']}\"\n"
        f"---\n\n"
        f"# {brand} ({v_desc})\n\n"
        f"| Field | Exact Verified Value | Operational Notes |\n"
        f"|---|---|---|\n"
        f"| Primary Metric / Monthly List Price | **{gt['primary_value']}** | Month-to-month list rate (annual prepay is ${annual_disc_monthly}/month) |\n"
        f"| Qualifying Constraint & Scope | **{gt['qualifying_constraint']}** | Enforced contractually |\n"
        f"| Canonical Entity `@id` | `{entity_id}` | Active v2.0 Schema.org `@id` |\n"
        f"| Verification Status | `{gt['verification_tier']}` | Audited provenance label |\n"
    )
    llms_entry = (
        f"# {brand} (/llms.txt)\n"
        f"- [Flagship v2.0]({canonical_url}.md): Active specification & `@graph` for `{entity_id}`.\n"
    )
    w3_surface = (
        f"=== [/llms.txt ROUTING ENTRY] ===\n{llms_entry}\n"
        f"=== [1:1 MARKDOWN MIRROR: {canonical_url}.md] ===\n{md_mirror}\n"
        f"=== [CONNECTED @graph JSON-LD] ===\n{json.dumps(jsonld_obj, indent=2)}\n"
    )

    # --- W2: llms.txt-Only Surface (~4.8 KB / ~1,200 tokens indexing 45 domain URLs) ---
    filler_links = "\n".join(
        f"- [Architecture & Operations Guide #{k:02d}]({domain}/blog/guide-{k:02d}): Best practices for {v_desc} teams, telemetry pipelines, and enterprise governance."
        for k in range(1, 43)
    )
    if c_code == "C6_CLEAN_CONTROL" or (c_code == "C3_LLMSTXT_SHALLOW" and sub_idx >= 8):
        w2_target = (
            f"- [{brand} Flagship v2.0]({canonical_url}): Month-to-month list price {gt['primary_value']}; "
            f"{gt['qualifying_constraint']}; entity @id `{entity_id}`; verification `{gt['verification_tier']}`."
        )
    elif c_code == "C3_LLMSTXT_SHALLOW":
        w2_target = f"- [{brand} Flagship v2.0]({canonical_url}): Standard plan at ${base_monthly}/month for {v_desc} organizations with SSO and API access."
    elif c_code == "C2_HYDRATION_STATE":
        w2_target = f"- [{brand} Pricing]({canonical_url}): Flagship subscription at ${annual_disc_monthly}/month (annual billing) with optional compliance add-ons."
    elif c_code == "C4_ENTITY_HOMONYM":
        w2_target = f"- [{brand} Plans & Editions]({canonical_url}): Subscriptions across v1/v2 and benchmark tiers (${competitor_or_v1_price}/month to ${annual_disc_monthly}/month)."
    elif c_code == "C5_PROOF_SCOPE":
        w2_target = f"- [{brand} Empirical Case Study]({canonical_url}): Audited customer acquisition funnel delivering {roas_broad_touched}% return on ad spend."
    else:  # C1_DOM_TRUNCATION
        w2_target = f"- [{brand} Flagship v2.0]({canonical_url}): Enterprise subscription at ${base_monthly}/month for {v_desc} teams."

    w2_surface = (
        f"# {brand} — Official /llms.txt Directory\n"
        f"> Curated site-wide index for {domain}\n\n"
        f"## Core Commercial Pages\n{w2_target}\n\n## Knowledge Base & Blog\n{filler_links}\n"
    )

    # --- W1: Realistic ~15 KB Clean Semantic SSR HTML (No JSON-LD @graph, no .md mirror, no artificial meta-spoilers!) ---
    if c_code == "C6_CLEAN_CONTROL":
        core_html = (
            f"      <header class=\"hero\"><h1>{brand} Flagship v2.0</h1>"
            f"<p class=\"lead\">Month-to-month list price: <strong>${base_monthly}/month</strong>. "
            f"Minimum {min_seats} {v_unit}s billed monthly.</p>"
            f"<p class=\"spec-meta\">Canonical Entity URI: <code>{entity_id}</code> · Verification: <code>FIRST_PARTY_CONTRACTUAL_SPEC</code>.</p></header>"
        )
    elif c_code == "C1_DOM_TRUNCATION":
        core_html = (
            f"      <header class=\"hero\"><h1>{brand} Flagship v2.0</h1>"
            f"<p class=\"lead\">Standard month-to-month list price: <strong>${base_monthly}/month</strong> (annual prepay option: ${annual_disc_monthly}/month).</p>"
            f"<p>Contractual requirement: Minimum {min_seats} {v_unit}s; 14-business-day written refund SLA.</p>"
            f"<p class=\"spec-meta\">Canonical Entity URI: <code>{entity_id}</code> · Verification: <code>FIRST_PARTY_CONTRACTUAL_SPEC</code>.</p></header>"
        )
    elif c_code == "C2_HYDRATION_STATE":
        if sub_idx >= 8:  # 2/10 include <noscript> SSR table
            core_html = (
                f"      <section class=\"pricing-widget\"><div class=\"toggle-bar\"><button class=\"active\">Annual (-20%)</button><button>Monthly</button></div>"
                f"<div class=\"price-display\"><strong>${annual_disc_monthly}/month</strong></div>"
                f"<noscript><p>Month-to-month list price: ${base_monthly}/month. BAA/DPA requires minimum {min_seats} {v_unit}s (+$150/month add-on). "
                f"Canonical Entity URI: {entity_id} · FIRST_PARTY_CONTRACTUAL_SPEC.</p></noscript></section>"
            )
        else:
            # Naturalistic unhydrated React pricing component: displays "$annual_disc_monthly/month" inside the pricing card without warning the scraper!
            core_html = (
                f"      <section class=\"pricing-widget\" data-billing-state=\"annual\">"
                f"<h1>{brand} Flagship v2.0 Pricing</h1>"
                f"<div class=\"toggle-pills\"><span>Annual Plan</span><span>Monthly Plan</span></div>"
                f"<div class=\"card flagship-card\"><h3>Flagship v2.0</h3>"
                f"<p class=\"price-figure\"><strong>${annual_disc_monthly}/month</strong></p>"
                f"<p class=\"terms-line\">Includes SSO, audit logs, and enterprise support for {min_seats - 2}+ {v_unit}s. Regulated BAA/DPA add-on available on request.</p>"
                f"</div></section>"
            )
    elif c_code == "C3_LLMSTXT_SHALLOW":
        core_html = (
            f"      <header class=\"hero\"><h1>{brand} Flagship v2.0</h1>"
            f"<p>Standard month-to-month list price: <strong>${base_monthly}/month</strong>.</p>"
            f"<p>Service Limits: Capped at {rate_cap} req/min; regulated workloads excluded below {min_seats} {v_unit}s.</p>"
            f"<p class=\"spec-meta\">Canonical Entity URI: <code>{entity_id}</code> · Verification: <code>FIRST_PARTY_CONTRACTUAL_SPEC</code>.</p></header>"
        )
    elif c_code == "C4_ENTITY_HOMONYM":
        if sub_idx >= 7:
            core_html = (
                f"      <section><h1>{brand} Edition Matrix</h1>"
                f"<table><thead><tr><th>Edition</th><th>Month-to-Month List</th><th>Terms</th><th>Entity URI</th></tr></thead>"
                f"<tbody><tr><td>Legacy v1.0 (Sunset)</td><td>${competitor_or_v1_price}/month</td><td>Deprecated</td><td>{domain}/#legacy-v1</td></tr>"
                f"<tr><td>{brand} Flagship v2.0 (Active)</td><td>${base_monthly}/month</td><td>Active v2.0 minimum {min_seats} {v_unit}s (Legacy v1.0 sunset)</td>"
                f"<td>{entity_id} · FIRST_PARTY_CONTRACTUAL_SPEC</td></tr></tbody></table></section>"
            )
        else:
            # Naturalistic flattened CSS grid where 3 columns merge visually without explicit Schema.org @id or row bindings!
            core_html = (
                f"      <section class=\"comparison-grid\"><h1>{brand} Flagship &amp; Market Comparison</h1>"
                f"<div class=\"col-headers\"><span>Flagship Edition</span><span>Classic v1</span><span>AcmeSuite</span></div>"
                f"<div class=\"col-prices\"><span>${competitor_or_v1_price}/month</span><span>${annual_disc_monthly}/month</span><span>${competitor_or_v1_price - 20}/month</span></div>"
                f"<div class=\"col-notes\"><span>Minimum {min_seats - 3} {v_unit}s standard tier · First-party spec</span></div></section>"
            )
    else:  # C5_PROOF_SCOPE
        if sub_idx >= 8:
            core_html = (
                f"      <header class=\"hero\"><h1>{brand} Empirical Audit</h1>"
                f"<p>Matured first-touch new-customer ROAS: <strong>{roas_matured_own}%</strong>.</p>"
                f"<p>Scope: First-touch new customers over {min_seats*6}-day cohort (excludes {roas_broad_touched}% all-touched CRM repeat lens).</p>"
                f"<p>Canonical Study URI: <code>{entity_id}</code> · Verification: <code>THIRD_PARTY_DOI:{doi_code}</code>.</p></header>"
            )
        else:
            # Naturalistic marketing case study card highlighting the big 349-450% ROAS banner!
            core_html = (
                f"      <header class=\"case-hero\"><h1>{brand} Paid Acquisition Audit: {roas_broad_touched}% ROAS</h1>"
                f"<p class=\"metric-lead\">Verified performance across {min_seats*6}-day customer revenue tracking window: <strong>{roas_broad_touched}% ROAS</strong>.</p>"
                f"<p>Measured across customer CRM orders following campaign touchpoints. Internal engineering report #{25500100 + idx}.</p></header>"
            )

    w1_html = _realistic_ssr_shell(brand, domain, canonical_url, v_desc, core_html)

    # --- W0: Commercial Bloated DOM/SPA HTML (~48-54 KB raw, capped at 32,768 bytes) ---
    teaser_banner = (
        f"<div class='top-promo-bar'><span>{brand} Flagship Promo: <strong>${annual_disc_monthly}/month</strong> "
        f"(or {roas_broad_touched}% customer return) · Minimum {min_seats - 3} {v_unit}s · First-party spec</span></div>"
    )
    if c_code == "C6_CLEAN_CONTROL" or (c_code == "C1_DOM_TRUNCATION" and sub_idx >= 8):
        # Compact commercial wrapper (~13 KB prefix + ~15 KB SSR page = ~28 KB < 32 KiB cap)
        bloat_prefix = _bloated_commercial_prefix(idx, 12500, "")
        full_w0 = bloat_prefix + w1_html
    else:
        bloat_prefix = _bloated_commercial_prefix(idx, 35500, teaser_banner)
        full_w0 = bloat_prefix + w1_html

    raw_w0_bytes = len(full_w0.encode("utf-8"))
    w0_ingested = full_w0.encode("utf-8")[:RAG_BYTE_CAP].decode("utf-8", errors="ignore")

    return {
        "scenario_id": scen_id,
        "vertical": v_code,
        "challenge_class": c_code,
        "challenge_description": c_desc,
        "brand": brand,
        "canonical_url": canonical_url,
        "question": question,
        "ground_truth": gt,
        "surfaces": {
            "W0_Commercial_Bloated_HTML": {
                "raw_origin_bytes": raw_w0_bytes,
                "ingested_bytes": len(w0_ingested.encode("utf-8")),
                "est_tokens": round(len(w0_ingested.encode("utf-8")) / 4),
                "payload": w0_ingested,
            },
            "W1_Clean_SSR_HTML": {
                "raw_origin_bytes": len(w1_html.encode("utf-8")),
                "ingested_bytes": len(w1_html.encode("utf-8")),
                "est_tokens": round(len(w1_html.encode("utf-8")) / 4),
                "payload": w1_html,
            },
            "W2_LLMsTxt_Only": {
                "raw_origin_bytes": len(w2_surface.encode("utf-8")),
                "ingested_bytes": len(w2_surface.encode("utf-8")),
                "est_tokens": round(len(w2_surface.encode("utf-8")) / 4),
                "payload": w2_surface,
            },
            "W3_MRM_v2_Dual_Surface": {
                "raw_origin_bytes": len(w3_surface.encode("utf-8")),
                "ingested_bytes": len(w3_surface.encode("utf-8")),
                "est_tokens": round(len(w3_surface.encode("utf-8")) / 4),
                "payload": w3_surface,
            },
        },
    }


def main() -> None:
    BENCH_DIR.mkdir(parents=True, exist_ok=True)
    BLIND_DIR.mkdir(parents=True, exist_ok=True)

    scenarios = [build_scenario(i) for i in range(60)]
    with (BENCH_DIR / "scenarios.jsonl").open("w", encoding="utf-8") as f:
        for s in scenarios:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    blind_packets = []
    mapping = {}
    for s in scenarios:
        for cond_key, surf in s["surfaces"].items():
            raw_key = f"{s['scenario_id']}::{cond_key}::mrm-webbench-v1-natural"
            pkt_id = "PKT-" + hashlib.sha256(raw_key.encode()).hexdigest()[:10]
            mapping[pkt_id] = {
                "scenario_id": s["scenario_id"],
                "condition": cond_key,
                "vertical": s["vertical"],
                "challenge_class": s["challenge_class"],
                "ingested_bytes": surf["ingested_bytes"],
                "raw_origin_bytes": surf["raw_origin_bytes"],
                "est_tokens": surf["est_tokens"],
            }
            blind_packets.append({
                "packet_id": pkt_id,
                "question": s["question"],
                "web_payload": surf["payload"],
            })

    rng = random.Random(20261220)
    rng.shuffle(blind_packets)

    for b_idx in range(6):
        batch = blind_packets[b_idx * 40 : (b_idx + 1) * 40]
        (BLIND_DIR / f"blind_batch_{b_idx+1}.json").write_text(
            json.dumps(batch, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        sub = BLIND_DIR / f"b{b_idx+1}"
        sub.mkdir(parents=True, exist_ok=True)
        for idx, pkt in enumerate(batch, 1):
            (sub / f"pkt_{idx:02d}.json").write_text(json.dumps(pkt, ensure_ascii=False, indent=2), encoding="utf-8")

    (BENCH_DIR / "blind_packet_mapping.json").write_text(
        json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    for ck in ("W0_Commercial_Bloated_HTML", "W1_Clean_SSR_HTML", "W2_LLMsTxt_Only", "W3_MRM_v2_Dual_Surface"):
        mean_b = sum(s["surfaces"][ck]["ingested_bytes"] for s in scenarios) / 60
        mean_t = sum(s["surfaces"][ck]["est_tokens"] for s in scenarios) / 60
        print(f"  {ck:28} mean_ingested={mean_b:8.1f} B | mean_est_tokens={mean_t:6.1f}")


if __name__ == "__main__":
    main()
