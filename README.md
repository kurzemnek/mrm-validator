# MRM-WebBench v1.0 & `mrm-inspect` (CLI + Chrome Web Store Inspector)

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT) [![MRM Standard](https://img.shields.io/badge/Standard-MRM%20v2.0-0284c7)](https://kurzemnek.ru/method)

> **Paper II in the Machine-Readable Marketing (MRM v2.0) Working Paper Series** *(Companion to Paper I `MRM-GuardBench v1.2`, CERN Zenodo Concept DOI: [`10.5281/zenodo.25429504`](https://doi.org/10.5281/zenodo.25429504))*  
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

*Exact two-sided paired McNemar tests: `W3 vs W0` `p = 7.11e-15` (`48` vs `0`); `W3 vs W2` `p = 7.11e-15` (`48` vs `0`); `W3 vs W1` `p = 2.38e-07` (`23` vs `0`). Assumptions & Sensitivity: Token estimates use the **`1 token ≈ 4 UTF-8 bytes` assumption** (`9.71x` compression vs. `W1`, `15.22x` ingested / `24.16x` raw bytes vs. `W0`, and **`76.09x`** exact unrounded factual density gain vs. `W0` [`15.75x` vs. `W1`] are scale-invariant); `W0` imposes a **`32.0 KiB` (`32,768 B`) single-fetch RAG scraper cap assumption** (lifting this cap above `60 KiB` shifts `W0` Pass@4 from `20.00%` to `W1`'s `61.67%`, though live commercial storefront `zerocoder.ru` at `2.38 MiB` [`2,499,618 B`] exceeds even a `512 KiB` cap by `4.77x`).*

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
