#!/usr/bin/env node
/**
 * mrm-inspect — CLI Validator for Machine-Readable Marketing (MRM v2.0)
 * Usage:
 *   npx mrm-inspect https://kurzemnek.ru/method [--json]
 */

import {
  MRM_CANONICAL_URL,
  computeMwpsScore,
  evaluateHtmlDom,
  evaluateJsonLd,
  evaluateRobotsTxt,
} from "../lib/inspector-core.mjs";

const USER_AGENT = "MRM-Inspector/1.0 (+https://kurzemnek.ru/method)";

async function fetchSafe(url, timeoutMs = 15000) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(url, {
      headers: { "User-Agent": USER_AGENT, Accept: "*/*" },
      redirect: "follow",
      signal: ctrl.signal,
    });
    const text = await res.text();
    const ct = (res.headers.get("content-type") || "").toLowerCase();
    const xRobots = (res.headers.get("x-robots-tag") || "").toLowerCase();
    const isHtmlFallback =
      ct.includes("text/html") || /^\s*<!doctype\s+html|^\s*<html\b/i.test(text);
    return {
      url,
      status: res.status,
      contentType: ct,
      xRobotsTag: xRobots,
      bytes: Buffer.byteLength(text, "utf8"),
      isHtmlFallback,
      text,
    };
  } catch (err) {
    return {
      url,
      status: 0,
      contentType: "",
      xRobotsTag: "",
      bytes: 0,
      isHtmlFallback: false,
      text: "",
      error: String(err?.message || err),
    };
  } finally {
    clearTimeout(timer);
  }
}

export async function inspectUrl(rawUrl) {
  const parsedUrl = new URL(rawUrl.startsWith("http") ? rawUrl : `https://${rawUrl}`);
  const origin = parsedUrl.origin;
  const targetUrl = parsedUrl.toString();

  const [pageRes, robotsRes, llmsRes, llmsFullRes, agentsRes] = await Promise.all([
    fetchSafe(targetUrl),
    fetchSafe(`${origin}/robots.txt`),
    fetchSafe(`${origin}/llms.txt`),
    fetchSafe(`${origin}/llms-full.txt`),
    fetchSafe(`${origin}/AGENTS.md`),
  ]);

  const dom = evaluateHtmlDom(pageRes.text, targetUrl);
  const jsonLd = evaluateJsonLd(pageRes.text);
  const robotsParsed = robotsRes.status === 200 ? evaluateRobotsTxt(robotsRes.text) : null;

  // Candidate 1:1 Markdown mirror resolution order:
  // 1. <link rel="alternate" type="text/markdown" href="...">
  // 2. <path>.md (for non-root paths)
  // 3. <path>/index.md
  // 4. Visible body *.md link if same-page mirror
  const candidates = [];
  if (dom.alternateMarkdownHref) {
    candidates.push(new URL(dom.alternateMarkdownHref, targetUrl).toString());
  }
  const cleanPath = parsedUrl.pathname.replace(/\/+$/, "");
  if (cleanPath && cleanPath !== "") {
    candidates.push(`${origin}${cleanPath}.md`);
    candidates.push(`${origin}${cleanPath}/index.md`);
  } else {
    candidates.push(`${origin}/index.md`);
  }
  if (dom.bodyMarkdownHref) {
    candidates.push(new URL(dom.bodyMarkdownHref, targetUrl).toString());
  }

  let mdRes = { status: 404, bytes: 0, isHtmlFallback: true, text: "", xRobotsTag: "" };
  for (const cand of [...new Set(candidates)]) {
    const r = await fetchSafe(cand, 10000);
    if (r.status === 200 && !r.isHtmlFallback && r.bytes >= 200) {
      mdRes = r;
      break;
    }
  }

  const probe = {
    targetUrl,
    origin,
    robots: {
      status: robotsRes.status,
      bytes: robotsRes.bytes,
      parsed: robotsParsed,
    },
    llmsTxt: {
      status: llmsRes.status,
      bytes: llmsRes.bytes,
      isHtmlFallback: llmsRes.isHtmlFallback,
      hasAgentAttributionOrSpec:
        /AGENTS\.md|\.md\b|schema|json-ld|blueprint|specification/i.test(llmsRes.text || ""),
    },
    llmsFullTxt: {
      status: llmsFullRes.status,
      bytes: llmsFullRes.bytes,
      isHtmlFallback: llmsFullRes.isHtmlFallback,
    },
    agentsMd: {
      status: agentsRes.status,
      bytes: agentsRes.bytes,
      isHtmlFallback: agentsRes.isHtmlFallback,
    },
    jsonLd,
    dom,
    markdownMirror: {
      url: mdRes.url || null,
      status: mdRes.status,
      bytes: mdRes.bytes,
      isHtmlFallback: mdRes.isHtmlFallback,
      hasNoindexHeader: (mdRes.xRobotsTag || "").includes("noindex"),
      hasCanonicalFrontmatter: /canonical_url:|Источник:\s*https?:\/\//i.test(
        (mdRes.text || "").slice(0, 1200)
      ),
    },
  };

  const report = computeMwpsScore(probe);
  return { ...report, rawProbe: { dom, jsonLd, markdownMirrorUrl: probe.markdownMirror.url, markdownMirrorBytes: probe.markdownMirror.bytes, llmsTxtBytes: llmsRes.bytes } };
}

async function main() {
  const args = process.argv.slice(2);
  const jsonMode = args.includes("--json");
  const urls = args.filter((a) => !a.startsWith("--"));

  if (urls.length === 0) {
    console.error("Usage: mrm-inspect <url> [url2 ...] [--json]");
    console.error(`Standard: ${MRM_CANONICAL_URL}`);
    process.exit(1);
  }

  const results = [];
  for (const u of urls) {
    results.push(await inspectUrl(u));
  }

  if (jsonMode) {
    console.log(JSON.stringify(results.length === 1 ? results[0] : results, null, 2));
    return;
  }

  for (const r of results) {
    console.log(`\n======================================================================`);
    console.log(`MRM / GEO Web Packaging Audit: ${r.targetUrl}`);
    console.log(`MWPS v2.0 Score: ${r.totalScore} / ${r.maxScore}  [${r.tier}]`);
    console.log(`Token Compression Ratio: ${r.tokenCompressionRatio}x`);
    console.log(`======================================================================`);
    for (const [k, layer] of Object.entries(r.breakdown)) {
      console.log(`  ${k.padEnd(28)} ${String(layer.score).padStart(2)}/${layer.max}`);
      for (const n of layer.notes) {
        console.log(`    - ${n}`);
      }
    }
    console.log(`Reference Standard: ${r.reference}`);
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((e) => {
    console.error(e);
    process.exit(1);
  });
}
