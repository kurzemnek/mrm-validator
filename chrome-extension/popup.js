import {
  computeMwpsScore,
  evaluateHtmlDom,
  evaluateJsonLd,
  evaluateRobotsTxt,
} from "./inspector-core.mjs";

const LAYER_LABELS = {
  L1_robots_governance: "L1 · AI-Crawler robots.txt",
  L2_agent_manifest: "L2 · Agent Manifest (llms.txt)",
  L3_jsonld_entity_graph: "L3 · Connected @graph JSON-LD",
  L4_markdown_mirrors: "L4 · 1:1 Markdown Mirrors",
  L5_ssr_token_efficiency: "L5 · SSR & Token Efficiency",
};

async function fetchOriginFile(url) {
  try {
    const res = await fetch(url, { credentials: "omit", cache: "no-store" });
    const text = await res.text();
    const ct = (res.headers.get("content-type") || "").toLowerCase();
    const xRobots = (res.headers.get("x-robots-tag") || "").toLowerCase();
    const isHtmlFallback =
      ct.includes("text/html") || /^\s*<!doctype\s+html|^\s*<html\b/i.test(text);
    const bytes = new TextEncoder().encode(text).length;
    return { url, status: res.status, bytes, isHtmlFallback, xRobotsTag: xRobots, text };
  } catch {
    return { url, status: 0, bytes: 0, isHtmlFallback: true, xRobotsTag: "", text: "" };
  }
}

async function runAudit() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab || !tab.url || !/^https?:\/\//i.test(tab.url)) {
    document.getElementById("targetUrl").textContent = "Open an HTTP/HTTPS page to inspect.";
    document.getElementById("tierLabel").textContent = "Browser internal pages cannot be audited.";
    return;
  }

  const parsed = new URL(tab.url);
  const origin = parsed.origin;
  document.getElementById("targetUrl").textContent = tab.url;

  // Read rendered DOM HTML via read-only activeTab scripting + raw SSR HTML via same-origin fetch
  let htmlText = "";
  const ssrRes = await fetchOriginFile(tab.url);
  if (ssrRes.status === 200 && ssrRes.text) {
    htmlText = ssrRes.text;
  } else {
    const [{ result }] = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => document.documentElement.outerHTML,
    });
    htmlText = result || "";
  }

  const [robotsRes, llmsRes, llmsFullRes, agentsRes] = await Promise.all([
    fetchOriginFile(`${origin}/robots.txt`),
    fetchOriginFile(`${origin}/llms.txt`),
    fetchOriginFile(`${origin}/llms-full.txt`),
    fetchOriginFile(`${origin}/AGENTS.md`),
  ]);

  const dom = evaluateHtmlDom(htmlText, tab.url);
  const jsonLd = evaluateJsonLd(htmlText);
  const robotsParsed = robotsRes.status === 200 ? evaluateRobotsTxt(robotsRes.text) : null;

  const candidates = [];
  if (dom.alternateMarkdownHref) {
    candidates.push(new URL(dom.alternateMarkdownHref, tab.url).toString());
  }
  const cleanPath = parsed.pathname.replace(/\/+$/, "");
  if (cleanPath) {
    candidates.push(`${origin}${cleanPath}.md`, `${origin}${cleanPath}/index.md`);
  } else {
    candidates.push(`${origin}/index.md`);
  }
  if (dom.bodyMarkdownHref) {
    candidates.push(new URL(dom.bodyMarkdownHref, tab.url).toString());
  }

  let mdRes = { status: 404, bytes: 0, isHtmlFallback: true, xRobotsTag: "", text: "" };
  for (const cand of [...new Set(candidates)]) {
    const r = await fetchOriginFile(cand);
    if (r.status === 200 && !r.isHtmlFallback && r.bytes >= 200) {
      mdRes = r;
      break;
    }
  }

  const report = computeMwpsScore({
    targetUrl: tab.url,
    origin,
    robots: { status: robotsRes.status, bytes: robotsRes.bytes, parsed: robotsParsed },
    llmsTxt: {
      status: llmsRes.status,
      bytes: llmsRes.bytes,
      isHtmlFallback: llmsRes.isHtmlFallback,
      hasAgentAttributionOrSpec: /AGENTS\.md|\.md\b|schema|json-ld|blueprint|specification/i.test(
        llmsRes.text || ""
      ),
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
  });

  const scoreBox = document.getElementById("scoreBox");
  scoreBox.textContent = `${report.totalScore}`;
  scoreBox.className =
    "score-box " +
    (report.totalScore >= 80 ? "score-ok" : report.totalScore >= 50 ? "score-warn" : "score-bad");
  document.getElementById("tierLabel").textContent = report.tier;
  document.getElementById("compressionBadge").textContent = `Token compression: ${report.tokenCompressionRatio}x`;

  const container = document.getElementById("layers");
  container.innerHTML = "";
  for (const [key, layer] of Object.entries(report.breakdown)) {
    const card = document.createElement("div");
    card.className = "layer-card";
    const notesHtml = layer.notes.map((n) => `<li>${n.replace(/</g, "&lt;")}</li>`).join("");
    card.innerHTML = `
      <div class="layer-top">
        <span>${LAYER_LABELS[key] || key}</span>
        <span>${layer.score} / ${layer.max}</span>
      </div>
      <ul class="layer-notes">${notesHtml}</ul>
    `;
    container.appendChild(card);
  }
}

runAudit();
