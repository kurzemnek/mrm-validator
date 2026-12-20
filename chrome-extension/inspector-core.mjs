/**
 * MRM Web Packaging Score (MWPS v2.0) — Deterministic 100-Point Core Engine
 * Architecture: Machine-Readable Marketing by Valeriy Kurzemnek (https://kurzemnek.ru/method)
 *
 * Shared zero-dependency ES module used identically by:
 *   1. `bin/mrm-inspect.mjs` (Node.js / npx CLI validator)
 *   2. `chrome-extension/` (Manifest V3 Browser Inspector)
 */

export const MRM_STANDARD_VERSION = "2.0";
export const MRM_CANONICAL_URL = "https://kurzemnek.ru/method";

export const PRIMARY_AI_BOTS = [
  "OAI-SearchBot",
  "PerplexityBot",
  "ClaudeBot",
  "GPTBot",
  "Google-Extended",
];

/**
 * Parse robots.txt and determine whether a specific User-Agent is blocked on root `/`.
 */
export function evaluateRobotsTxt(robotsText) {
  if (!robotsText || typeof robotsText !== "string") {
    return {
      present: false,
      wildcardBlocked: false,
      permittedBots: [],
      blockedBots: [...PRIMARY_AI_BOTS],
      explicitAiStanzas: [],
      hasSitemapDirective: false,
    };
  }

  const lines = robotsText
    .split(/\r?\n/)
    .map((l) => l.replace(/#.*$/, "").trim())
    .filter(Boolean);

  const groups = [];
  let currentAgents = [];
  let currentRules = [];

  for (const line of lines) {
    const idx = line.indexOf(":");
    if (idx === -1) continue;
    const field = line.slice(0, idx).trim().toLowerCase();
    const val = line.slice(idx + 1).trim();

    if (field === "user-agent") {
      if (currentRules.length > 0) {
        groups.push({ agents: currentAgents, rules: currentRules });
        currentAgents = [];
        currentRules = [];
      }
      currentAgents.push(val);
    } else if (field === "allow" || field === "disallow") {
      if (currentAgents.length === 0) currentAgents.push("*");
      currentRules.push({ type: field, path: val });
    }
  }
  if (currentAgents.length > 0) {
    groups.push({ agents: currentAgents, rules: currentRules });
  }

  const hasSitemapDirective = /(?:^|\n)\s*Sitemap:\s*https?:\/\//i.test(robotsText);

  function isBotBlockedRoot(botName) {
    const botLc = botName.toLowerCase();
    const specificRules = [];
    const wildcardRules = [];
    for (const g of groups) {
      const agentsLc = g.agents.map((a) => a.toLowerCase());
      if (agentsLc.includes(botLc)) {
        specificRules.push(...g.rules);
      } else if (agentsLc.includes("*")) {
        wildcardRules.push(...g.rules);
      }
    }
    const rules = specificRules.length > 0 ? specificRules : wildcardRules;
    let blocked = false;
    for (const r of rules) {
      if (r.type === "disallow" && r.path === "/") blocked = true;
      if (r.type === "allow" && r.path === "/") blocked = false;
    }
    return blocked;
  }

  const wildcardBlocked = isBotBlockedRoot("*");
  const permittedBots = [];
  const blockedBots = [];
  const explicitAiStanzas = [];

  for (const bot of PRIMARY_AI_BOTS) {
    if (new RegExp(`User-agent:\\s*${bot}\\b`, "i").test(robotsText)) {
      explicitAiStanzas.push(bot);
    }
    if (isBotBlockedRoot(bot)) {
      blockedBots.push(bot);
    } else {
      permittedBots.push(bot);
    }
  }

  return {
    present: true,
    wildcardBlocked,
    permittedBots,
    blockedBots,
    explicitAiStanzas,
    hasSitemapDirective,
  };
}

/**
 * Extract and analyze JSON-LD blocks from raw HTML.
 */
export function evaluateJsonLd(htmlText) {
  if (!htmlText) {
    return {
      blockCount: 0,
      validBlocks: 0,
      nodeCount: 0,
      hasGraphArray: false,
      types: [],
      idCount: 0,
      crossRefCount: 0,
      provenanceCount: 0,
    };
  }

  const scriptRegex = /<script[^>]+type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi;
  let match;
  let blockCount = 0;
  let validBlocks = 0;
  let hasGraphArray = false;
  const nodes = [];

  while ((match = scriptRegex.exec(htmlText)) !== null) {
    blockCount += 1;
    const raw = match[1].trim();
    if (!raw) continue;
    try {
      const parsed = JSON.parse(raw);
      validBlocks += 1;
      const items = Array.isArray(parsed) ? parsed : [parsed];
      for (const item of items) {
        if (item && typeof item === "object") {
          if (Array.isArray(item["@graph"])) {
            hasGraphArray = true;
            for (const gNode of item["@graph"]) {
              if (gNode && typeof gNode === "object") nodes.push(gNode);
            }
          } else {
            nodes.push(item);
          }
        }
      }
    } catch {
      // Invalid JSON-LD block ignored
    }
  }

  const typesSet = new Set();
  const declaredIds = new Set();
  let provenanceCount = 0;

  for (const n of nodes) {
    const t = n["@type"];
    if (Array.isArray(t)) t.forEach((x) => typesSet.add(String(x)));
    else if (t) typesSet.add(String(t));

    if (typeof n["@id"] === "string" && n["@id"].trim()) {
      declaredIds.add(n["@id"].trim());
    }
    for (const key of ["sameAs", "identifier", "citation", "isBasedOn", "license"]) {
      if (n[key]) provenanceCount += 1;
    }
  }

  // Count internal @id cross-references across properties
  let crossRefCount = 0;
  function walkRefs(obj, isTop = false) {
    if (!obj || typeof obj !== "object") return;
    if (Array.isArray(obj)) {
      obj.forEach((v) => walkRefs(v, false));
      return;
    }
    if (!isTop && typeof obj["@id"] === "string" && Object.keys(obj).length <= 2) {
      crossRefCount += 1;
    }
    for (const [k, v] of Object.entries(obj)) {
      if (k === "@id" && isTop) continue;
      walkRefs(v, false);
    }
  }
  nodes.forEach((n) => walkRefs(n, true));

  return {
    blockCount,
    validBlocks,
    nodeCount: nodes.length,
    hasGraphArray,
    types: [...typesSet],
    idCount: declaredIds.size,
    crossRefCount,
    provenanceCount,
  };
}

/**
 * Inspect HTML DOM metadata for Markdown alternate links, semantic landmarks, and visible text ratio.
 */
export function evaluateHtmlDom(htmlText, pageUrl = "") {
  const utf8Len = (s) => new TextEncoder().encode(s || "").length;
  const htmlBytes = utf8Len(htmlText);
  const altMdRegex = /<link[^>]+rel=["'][^"']*alternate[^"']*["'][^>]+type=["']text\/markdown["'][^>]*>|<link[^>]+type=["']text\/markdown["'][^>]+rel=["'][^"']*alternate[^"']*["'][^>]*>/i;
  const altMatch = (htmlText || "").match(altMdRegex);
  let alternateMarkdownHref = null;
  if (altMatch) {
    const hrefM = altMatch[0].match(/href=["']([^"']+)["']/i);
    if (hrefM) alternateMarkdownHref = hrefM[1];
  }

  // Check visible anchor links to .md files
  const bodyMdLinkMatch = (htmlText || "").match(/<a[^>]+href=["']([^"'#?]+\.md)["'][^>]*>/i);
  const bodyMarkdownHref = bodyMdLinkMatch ? bodyMdLinkMatch[1] : null;

  const hasMainOrArticle = /<(main|article)\b/i.test(htmlText || "");
  const hasH1 = /<h1\b/i.test(htmlText || "");

  // Strip scripts, styles, SVGs, tags to estimate clean visible SSR prose
  const stripped = (htmlText || "")
    .replace(/<script[\s\S]*?<\/script>/gi, " ")
    .replace(/<style[\s\S]*?<\/style>/gi, " ")
    .replace(/<svg[\s\S]*?<\/svg>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/\s+/g, " ")
    .trim();
  const visibleTextBytes = utf8Len(stripped);

  return {
    pageUrl,
    htmlBytes,
    estimatedHtmlTokens: Math.round(htmlBytes / 4),
    visibleTextBytes,
    visibleTextChars: stripped.length,
    hasMainOrArticle,
    hasH1,
    alternateMarkdownHref,
    bodyMarkdownHref,
  };
}

/**
 * Compute deterministic 0-100 MRM Web Packaging Score (MWPS v2.0) from collected probe artifacts.
 */
export function computeMwpsScore(probe) {
  const breakdown = {
    L1_robots_governance: { score: 0, max: 20, notes: [] },
    L2_agent_manifest: { score: 0, max: 20, notes: [] },
    L3_jsonld_entity_graph: { score: 0, max: 20, notes: [] },
    L4_markdown_mirrors: { score: 0, max: 20, notes: [] },
    L5_ssr_token_efficiency: { score: 0, max: 20, notes: [] },
  };

  // --- L1: AI-Crawler Access & robots.txt Governance (0-20) ---
  const rob = probe.robots || {};
  if (rob.status === 200 && rob.parsed?.present && !rob.parsed.wildcardBlocked) {
    breakdown.L1_robots_governance.score += 5;
    breakdown.L1_robots_governance.notes.push("/robots.txt HTTP 200 and root crawlable (+5)");
  } else {
    breakdown.L1_robots_governance.notes.push("/robots.txt missing or blocks wildcard root (+0)");
  }
  const permittedCount = rob.parsed?.permittedBots?.length ?? 0;
  const botPts = permittedCount * 2;
  breakdown.L1_robots_governance.score += botPts;
  breakdown.L1_robots_governance.notes.push(
    `${permittedCount}/5 primary AI crawlers permitted (+${botPts})`
  );
  if (rob.parsed?.hasSitemapDirective) {
    breakdown.L1_robots_governance.score += 3;
    breakdown.L1_robots_governance.notes.push("Sitemap directive declared in robots.txt (+3)");
  }
  if ((rob.parsed?.explicitAiStanzas?.length ?? 0) >= 3) {
    breakdown.L1_robots_governance.score += 2;
    breakdown.L1_robots_governance.notes.push("Explicit AI crawler governance stanzas present (+2)");
  }

  // --- L2: Curated Agent Routing Manifest: llms.txt & llms-full.txt / AGENTS.md (0-20) ---
  const llms = probe.llmsTxt || {};
  if (llms.status === 200 && !llms.isHtmlFallback && llms.bytes >= 200) {
    breakdown.L2_agent_manifest.score += 8;
    breakdown.L2_agent_manifest.notes.push(`/llms.txt valid Markdown (${llms.bytes} B) (+8)`);
    if (llms.bytes >= 1024 && llms.bytes <= 32768) {
      breakdown.L2_agent_manifest.score += 6;
      breakdown.L2_agent_manifest.notes.push("/llms.txt fits <32 KiB single-turn context budget (+6)");
    } else {
      breakdown.L2_agent_manifest.score += 3;
      breakdown.L2_agent_manifest.notes.push("/llms.txt outside optimal 1-32 KiB budget (+3)");
    }
  } else {
    breakdown.L2_agent_manifest.notes.push("/llms.txt absent or returns HTML fallback (+0)");
  }
  const llmsFull = probe.llmsFullTxt || {};
  if (llmsFull.status === 200 && !llmsFull.isHtmlFallback && llmsFull.bytes >= 500) {
    breakdown.L2_agent_manifest.score += 3;
    breakdown.L2_agent_manifest.notes.push(`/llms-full.txt extended corpus available (+3)`);
  }
  if (probe.agentsMd?.status === 200 && !probe.agentsMd?.isHtmlFallback) {
    breakdown.L2_agent_manifest.score += 3;
    breakdown.L2_agent_manifest.notes.push("Agent contract /AGENTS.md or blueprint manifest present (+3)");
  } else if (llms.hasAgentAttributionOrSpec) {
    breakdown.L2_agent_manifest.score += 3;
    breakdown.L2_agent_manifest.notes.push("Machine spec / blueprint endpoints indexed in /llms.txt (+3)");
  }

  // --- L3: Connected @graph JSON-LD Entity & Proof Schema (0-20) ---
  const jld = probe.jsonLd || {};
  if ((jld.validBlocks ?? 0) >= 1 && (jld.nodeCount ?? 0) >= 1) {
    breakdown.L3_jsonld_entity_graph.score += 6;
    breakdown.L3_jsonld_entity_graph.notes.push(
      `SSR JSON-LD detected (${jld.nodeCount} nodes: ${(jld.types || []).slice(0, 5).join(", ")}) (+6)`
    );
  } else {
    breakdown.L3_jsonld_entity_graph.notes.push("No valid SSR JSON-LD detected (+0)");
  }
  if ((jld.nodeCount ?? 0) >= 3 || jld.hasGraphArray) {
    breakdown.L3_jsonld_entity_graph.score += 4;
    breakdown.L3_jsonld_entity_graph.notes.push("Unified @graph or multi-entity schema (>=3 nodes) (+4)");
  }
  if ((jld.idCount ?? 0) >= 2 && ((jld.crossRefCount ?? 0) >= 1 || jld.hasGraphArray)) {
    breakdown.L3_jsonld_entity_graph.score += 4;
    breakdown.L3_jsonld_entity_graph.notes.push(`Persistent @id entity linkage (${jld.idCount} @ids) (+4)`);
  }
  if ((jld.provenanceCount ?? 0) >= 1) {
    const provPts = jld.provenanceCount >= 2 ? 6 : 3;
    breakdown.L3_jsonld_entity_graph.score += provPts;
    breakdown.L3_jsonld_entity_graph.notes.push(
      `External authority/DOI provenance anchors (${jld.provenanceCount}) (+${provPts})`
    );
  }

  // --- L4: DOM-Discoverable 1:1 Clean Markdown Mirrors (0-20) ---
  const md = probe.markdownMirror || {};
  const dom = probe.dom || {};
  if (md.status === 200 && !md.isHtmlFallback && (md.bytes ?? 0) >= 200) {
    breakdown.L4_markdown_mirrors.score += 8;
    breakdown.L4_markdown_mirrors.notes.push(`1:1 Markdown mirror HTTP 200 (${md.bytes} B) (+8)`);
  } else {
    breakdown.L4_markdown_mirrors.notes.push("No 1:1 Markdown mirror resolved for target URL (+0)");
  }
  if (dom.alternateMarkdownHref) {
    breakdown.L4_markdown_mirrors.score += 8;
    breakdown.L4_markdown_mirrors.notes.push(
      '<link rel="alternate" type="text/markdown"> in <head> (+8)'
    );
  } else if (dom.bodyMarkdownHref) {
    breakdown.L4_markdown_mirrors.score += 5;
    breakdown.L4_markdown_mirrors.notes.push("Visible <a href='*.md'> mirror link in DOM (+5)");
  }
  if (md.status === 200 && !md.isHtmlFallback && md.hasNoindexHeader) {
    breakdown.L4_markdown_mirrors.score += 4;
    breakdown.L4_markdown_mirrors.notes.push("X-Robots-Tag: noindex cannibalization guard on .md (+4)");
  } else if (md.status === 200 && !md.isHtmlFallback && md.hasCanonicalFrontmatter) {
    breakdown.L4_markdown_mirrors.score += 2;
    breakdown.L4_markdown_mirrors.notes.push("Canonical origin metadata declared inside .md mirror (+2)");
  }

  // --- L5: SSR Payload Signal-to-Noise & Token Efficiency (0-20) ---
  if (dom.hasMainOrArticle && dom.hasH1 && (dom.visibleTextChars ?? 0) >= 800) {
    breakdown.L5_ssr_token_efficiency.score += 8;
    breakdown.L5_ssr_token_efficiency.notes.push("Semantic SSR landmarks (<main>/<article>, <h1>, prose >=800 chars) (+8)");
  } else if ((dom.visibleTextChars ?? 0) >= 400) {
    breakdown.L5_ssr_token_efficiency.score += 4;
    breakdown.L5_ssr_token_efficiency.notes.push("Partial SSR text without full semantic landmarks (+4)");
  }
  const hb = dom.htmlBytes ?? 0;
  const hbKiB = (hb / 1024).toFixed(1);
  if (hb > 0 && hb <= 200_000) {
    breakdown.L5_ssr_token_efficiency.score += 6;
    breakdown.L5_ssr_token_efficiency.notes.push(`Compact SSR HTML payload (${hbKiB} KiB <= 200,000 B) (+6)`);
  } else if (hb > 200_000 && hb <= 500_000) {
    breakdown.L5_ssr_token_efficiency.score += 4;
    breakdown.L5_ssr_token_efficiency.notes.push(`Moderate SSR HTML payload (${hbKiB} KiB <= 500,000 B) (+4)`);
  } else if (hb > 500_000 && hb <= 1_500_000) {
    breakdown.L5_ssr_token_efficiency.score += 2;
    breakdown.L5_ssr_token_efficiency.notes.push(`Heavy HTML payload (${hbKiB} KiB) (+2)`);
  } else {
    breakdown.L5_ssr_token_efficiency.notes.push(
      `Bloated HTML payload (${hbKiB} KiB > 1,500,000 B; severe RAG truncation risk) (+0)`
    );
  }

  const cleanMachineBytes =
    md.status === 200 && !md.isHtmlFallback && md.bytes > 0
      ? md.bytes
      : llms.status === 200 && !llms.isHtmlFallback && llms.bytes > 0
      ? llms.bytes
      : 0;
  const compressionRatio = cleanMachineBytes > 0 && hb > 0 ? Number((hb / cleanMachineBytes).toFixed(2)) : 1.0;
  if (md.status === 200 && !md.isHtmlFallback && compressionRatio >= 4.0) {
    breakdown.L5_ssr_token_efficiency.score += 6;
    breakdown.L5_ssr_token_efficiency.notes.push(`1:1 Markdown token compression ${compressionRatio}x (>=4.0x) (+6)`);
  } else if (cleanMachineBytes > 0 && compressionRatio >= 2.0) {
    breakdown.L5_ssr_token_efficiency.score += 3;
    breakdown.L5_ssr_token_efficiency.notes.push(`Machine surface compression ${compressionRatio}x (+3)`);
  }

  const totalScore = Object.values(breakdown).reduce((acc, layer) => acc + layer.score, 0);
  let tier = "Tier 0 — Legacy Human-Only Web";
  if (totalScore >= 85) tier = "Tier 3 — MRM v2.0 Native Dual-Surface";
  else if (totalScore >= 60) tier = "Tier 2 — Structured Hybrid Packaging";
  else if (totalScore >= 35) tier = "Tier 1 — Partial / Routing-Only Packaging";

  return {
    standard: `Machine-Readable Marketing (MRM v${MRM_STANDARD_VERSION})`,
    reference: MRM_CANONICAL_URL,
    targetUrl: probe.targetUrl,
    origin: probe.origin,
    totalScore,
    maxScore: 100,
    tier,
    tokenCompressionRatio: compressionRatio,
    breakdown,
  };
}
