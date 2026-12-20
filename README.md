# `mrm-validator` — Machine-Readable Marketing (MRM v2.0) & GEO Validator

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Node.js >= 18](https://img.shields.io/badge/node-%3E%3D18.0.0-brightgreen.svg)](https://nodejs.org/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-success.svg)](https://kurzemnek.ru/method)
[![Standard: MRM v2.0](https://img.shields.io/badge/standard-MRM%20v2.0-indigo.svg)](https://kurzemnek.ru/method)

Zero-dependency Node.js CLI & ESM library that deterministically audits any website's readiness for **AI Search**, **Generative Engine Optimization (GEO)**, **LLM citations**, and **autonomous agents** according to Valery Kurzemnek's **[Machine-Readable Marketing (MRM v2.0)](https://kurzemnek.ru/method)** standard.

> **Русская документация ниже** — [перейти к разделу на русском языке](#русская-документация-mrm-v20-и-geo-валидатор).

---

## Why `mrm-validator`?

Modern discovery happens across two layers simultaneously: classic search engines (Google, Yandex) and LLM retrieval pipelines (`OAI-SearchBot`, `ChatGPT-User`, `Claude-SearchBot`, `PerplexityBot`, RAG indexers, and MCP agents). Sites frequently lose AI citations silently due to:

1. Missing or bloated `/llms.txt` exceeding the **32 KiB (`32,768` bytes) context-window index budget** defined in [MRM v2.0](https://kurzemnek.ru/method).
2. Missing `/llms-full.txt` corpus or `.md` Markdown twins (`<link rel="alternate" type="text/markdown">`), forcing agents to parse noisy JS/HTML hydration payloads.
3. Overbroad WAF or `robots.txt` rules blocking `OAI-SearchBot`, `PerplexityBot`, or `Claude-SearchBot` while intending only to restrict training scrapers.
4. Unlinked or malformed Schema.org JSON-LD lacking `@graph` / `@id` entity anchors and external `sameAs` verification proofs ([Proof Layer](https://kurzemnek.ru/proof)).
5. Accidental `noindex` headers, missing `<link rel="canonical">`, or duplicate `<h1>` headings.

`mrm-validator` checks all five engineering layers in parallel (<500 ms typical runtime) with **zero third-party runtime dependencies**.

---

## Quick Start (CLI)

Run instantly with `npx` (Node.js 18+):

```bash
npx mrm-validator https://kurzemnek.ru
```

Or install globally / in CI:

```bash
npm install -g mrm-validator
mrm-validator https://kurzemnek.ru --min-score 90
```

### Real CLI Output

```text
$ npx mrm-validator https://kurzemnek.ru

MRM v2.0 & GEO Readiness Audit (mrm-validator v1.0.0)
Target:   https://kurzemnek.ru/
Standard: https://kurzemnek.ru/method
Score:    100 / 100 (A+) in 407ms

  [PASS] 25/25  /llms.txt Index & 32 KiB Context Budget
               HTTP 200 · 31,492 B / 32,768 B · H1:yes · Quote:yes · Links:156
  [PASS] 15/15  /llms-full.txt Corpus & Markdown Twins
               llms-full.txt:HTTP 200 · <link rel=alternate markdown>:0 · .md twins:20
  [PASS] 20/20  /robots.txt AI-Search & Crawler Access
               HTTP 200 · Sitemaps:2 · Allowed:9/9 (explicit:1, wildcard:8, blocked:0)
  [PASS] 25/25  JSON-LD @graph Entity & sameAs Proof Linkage
               Blocks:1 · @graph:linked(4) · Types:[Person, Organization, ProfilePage] · @id:4 · sameAs:16
  [PASS] 15/15  Canonical, Metadata & Indexability Hygiene
               HTTP 200 · Title:yes · Desc:yes · Canonical:match · H1:1 · Indexable:yes

  AI Bot Matrix: OAI-SearchBot:wildcard · ChatGPT-User:wildcard · GPTBot:wildcard · Claude-SearchBot:wildcard · ClaudeBot:wildcard · PerplexityBot:wildcard · Google-Extended:wildcard · YandexBot:explicit · Googlebot:wildcard

  ✓ Full Machine-Readable Marketing (MRM v2.0) compliance verified.
```

### CLI Options

| Flag | Description |
| :--- | :--- |
| `--json` | Emit structured JSON report to `stdout` for dashboards, agents, or `jq` pipelines |
| `--min-score <0-100>` | Exit with code `1` if computed score is below threshold (CI/CD release gate) |
| `--timeout <ms>` | Per-request HTTP timeout in milliseconds (default: `15000`) |
| `-h, --help` | Display usage help |
| `-v, --version` | Print version (`1.0.0`) |

Respects standard [`NO_COLOR`](https://no-color.org/) environment variable automatically.

---

## MRM v2.0 100-Point Scoring Rubric

| Check ID | Layer Audited | Max Points | Deterministic Criteria |
| :--- | :--- | :---: | :--- |
| `llms-txt` | **`/llms.txt` Index & Budget** | **25** | HTTP 200 (`6`), `text/plain` or `text/markdown` (`3`), UTF-8 size strictly `< 32,768` bytes (`7`), top `# H1` (`3`), `> Blockquote` summary (`3`), `>= 3` canonical markdown links (`3`). |
| `markdown-twins` | **`/llms-full.txt` & `.md` Twins** | **15** | `/llms-full.txt` HTTP 200 via lightweight `HEAD` probe (`8`), `<link rel="alternate" type="text/markdown">` or `.md` twin URLs in `llms.txt`/HTML (`7`). |
| `robots-txt` | **`/robots.txt` AI-Search Access** | **20** | HTTP 200 `text/plain` (`4`), `Sitemap:` declaration (`4`), RFC 9309 evaluation across 9 crawlers (`OAI-SearchBot`, `ChatGPT-User`, `GPTBot`, `Claude-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`, `YandexBot`, `Googlebot`) distinguishing `explicit_allow`, `wildcard_allow`, and `disallowed` (`12`). |
| `json-ld` | **JSON-LD `@graph` & `sameAs`** | **25** | Valid JSON syntax across all `<script type="application/ld+json">` blocks (`6`), `@graph` or multi-entity linkage (`5`), recognized core Schema.org entities (`Organization`, `Person`, `WebSite`, `Article`, `SoftwareApplication`, `ProfilePage`, `BreadcrumbList`) (`6`), `@id` anchors (`4`), external `sameAs` verification URLs (`4`). |
| `canonical-hygiene` | **Canonical & Indexability** | **15** | Target HTTP 200 (`3`), `<title>` + `<meta name="description">` (`3`), same-origin `<link rel="canonical">` (`3`), single primary `<h1>` outside JS/RSC scripts (`3`), absence of `noindex` in `<meta>` or `X-Robots-Tag` (`3`). |

Grades: **`A+`** (`95–100`), **`A`** (`85–94`), **`B`** (`75–84`), **`C`** (`60–74`), **`D`** (`45–59`), **`F`** (`< 45`).

---

## Programmatic ESM Library Usage

```js
import { auditSite, parseRobotsTxt, extractJsonLd } from "mrm-validator";

const report = await auditSite("https://kurzemnek.ru", { timeout: 10000 });

console.log(report.score, report.grade); // 100 "A+"
for (const rec of report.recommendations) {
  console.log("Fix:", rec);
}
```

### CI/CD Release Gate (GitHub Actions)

```yaml
- name: Verify MRM v2.0 & GEO Readiness
  run: npx mrm-validator https://your-production-domain.com --min-score 85
```

---

## Русская документация: MRM v2.0 и GEO-валидатор

`mrm-validator` — открытая CLI-утилита и ESM-библиотека на Node.js **без единой внешней зависимости**, проверяющая готовность сайта к цитированию в ИИ-поиске (ChatGPT Search, Perplexity, Claude, Алиса / Яндекс Нейро, Google AI Overviews) и чтению автономными агентами по стандарту **[Машиночитаемый маркетинг (MRM v2.0)](https://kurzemnek.ru/method)** Валерия Курземнека.

### Что проверяет `mrm-validator` (шкала 0–100 баллов)

1. **`/llms.txt` и бюджет контекстного окна `< 32 КиБ` (25 баллов)** — статус HTTP 200, `text/plain` или `text/markdown`, размер строго меньше `32 768` байт в UTF-8 (чтобы поисковые и агентские раннеры читали карту сайта целиком без обрезки), наличие заголовка `# H1`, резюме `> цитатой` и канонических Markdown-ссылок.
2. **`/llms-full.txt` и Markdown-двойники `.md` (15 баллов)** — наличие полного корпуса `/llms-full.txt` (проверяется быстрым `HEAD`-запросом без скачивания мегабайтов) и чистых `.md`-версий страниц или `<link rel="alternate" type="text/markdown">`.
3. **`/robots.txt` для ИИ-поиска и поисковых роботов (20 баллов)** — директива `Sitemap:` и точный расчёт правил RFC 9309 (`explicit_allow`, `wildcard_allow`, `disallowed`) для 9 ботов: `OAI-SearchBot`, `ChatGPT-User`, `GPTBot`, `Claude-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`, `YandexBot`, `Googlebot`.
4. **Граф сущностей JSON-LD `@graph`, якоря `@id` и внешние доказательства `sameAs` (25 баллов)** — синтаксическая валидность всех блоков `<script type="application/ld+json">`, связность сущностей (`Organization`, `Person`, `WebSite`, `Article`, `SoftwareApplication`, `ProfilePage`, `BreadcrumbList`) и внешние верифицируемые ссылки `sameAs` ([уровень верификации Proof Layer](https://kurzemnek.ru/proof)).
5. **Каноническая и индексная гигиена (15 баллов)** — HTTP 200 целевой страницы, непустые `<title>` и `<meta name="description">`, `<link rel="canonical">` на своём домене, ровно один `<h1>` в разметке и отсутствие случайного `noindex` в `<meta name="robots">` или заголовке `X-Robots-Tag`.

### Быстрый запуск

```bash
# Проверка любого сайта в терминале
npx mrm-validator https://kurzemnek.ru

# Вывод отчёта в JSON для пайплайнов и ИИ-агентов
npx mrm-validator https://kurzemnek.ru --json

# Автоматический гейт в CI/CD (код возврата 1 при оценке ниже 85)
npx mrm-validator https://kurzemnek.ru --min-score 85
```

---

## Canonical References & MRM Ecosystem / Канонические материалы

- **Machine-Readable Marketing Overview (MRM v2.0):** [https://kurzemnek.ru/method](https://kurzemnek.ru/method)
- **Public MRM Loop Specification v1.0 (MM-01…MM-06):** [https://kurzemnek.ru/method/specification](https://kurzemnek.ru/method/specification)
- **Third-Party Verification & Proof Layer:** [https://kurzemnek.ru/proof](https://kurzemnek.ru/proof)
- **Open-Source CRM & 1C → SQLite Bridge for AI Agents:** [https://kurzemnek.ru/tools/bridge](https://kurzemnek.ru/tools/bridge)

## License

MIT © [Valery Kurzemnek](https://kurzemnek.ru)
