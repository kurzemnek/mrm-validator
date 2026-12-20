/**
 * mrm-validator — Zero-dependency validator for Machine-Readable Marketing (MRM v2.0) & GEO readiness.
 * Standard & Specification: https://kurzemnek.ru/method | https://kurzemnek.ru/method/specification
 * Author: Valery Kurzemnek <v@kurzemnek.ru> (https://kurzemnek.ru)
 * License: MIT
 */

export const MRM_STANDARD_VERSION = "2.0";
export const MRM_SPEC_URL = "https://kurzemnek.ru/method";
export const MRM_SPEC_DETAIL_URL = "https://kurzemnek.ru/method/specification";
export const LLMS_TXT_MAX_BYTES = 32768; // Strictly < 32 KiB (32,768 bytes)

export const AI_SEARCH_BOTS = Object.freeze([
  "OAI-SearchBot",
  "ChatGPT-User",
  "GPTBot",
  "Claude-SearchBot",
  "ClaudeBot",
  "PerplexityBot",
  "Google-Extended",
  "YandexBot",
  "Googlebot",
]);

const CORE_SCHEMA_TYPES = Object.freeze([
  "Organization",
  "Person",
  "WebSite",
  "Article",
  "SoftwareApplication",
  "ProfilePage",
  "BreadcrumbList",
]);

const USER_AGENT_HEADER =
  "mrm-validator/1.0.0 (+https://kurzemnek.ru/method; Machine-Readable Marketing Audit)";

/**
 * Computes a deterministic letter grade from a 0..100 MRM score.
 * @param {number} score
 * @returns {"A+" | "A" | "B" | "C" | "D" | "F"}
 */
export function computeGrade(score) {
  if (score >= 95) return "A+";
  if (score >= 85) return "A";
  if (score >= 75) return "B";
  if (score >= 60) return "C";
  if (score >= 45) return "D";
  return "F";
}

/**
 * Normalizes user-supplied URL input into a valid URL instance.
 * @param {string} rawUrl
 * @returns {URL}
 */
export function normalizeTargetUrl(rawUrl) {
  if (typeof rawUrl !== "string" || !rawUrl.trim()) {
    throw new TypeError("A non-empty target URL is required.");
  }
  const trimmed = rawUrl.trim();
  const withProtocol = /^https?:\/\//i.test(trimmed) ? trimmed : `https://${trimmed}`;
  const parsed = new URL(withProtocol);
  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    throw new TypeError(`Unsupported protocol "${parsed.protocol}". Use http:// or https://.`);
  }
  return parsed;
}

/**
 * Performs an HTTP fetch with an AbortController timeout.
 */
async function fetchWithTimeout(url, { timeout = 15000, method = "GET", headers = {}, fetchImpl = globalThis.fetch } = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(new Error(`Request timed out after ${timeout}ms`)), timeout);
  try {
    const response = await fetchImpl(url, {
      method,
      redirect: "follow",
      signal: controller.signal,
      headers: {
        "User-Agent": USER_AGENT_HEADER,
        Accept: "*/*",
        ...headers,
      },
    });
    return response;
  } finally {
    clearTimeout(timer);
  }
}

/**
 * Parses HTML tag attributes into a lowercase key -> string value dictionary.
 * Order-independent and handles single-quoted, double-quoted, and unquoted attributes.
 * @param {string} attrString
 * @returns {Record<string, string>}
 */
function parseHtmlAttributes(attrString) {
  const attrs = {};
  const attrRegex = /([a-zA-Z_:][-a-zA-Z0-9_:.]*)\s*(?:=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;
  for (const match of attrString.matchAll(attrRegex)) {
    const key = match[1].toLowerCase();
    const val = match[2] ?? match[3] ?? match[4] ?? "";
    attrs[key] = val;
  }
  return attrs;
}

/**
 * Strips comments, scripts, styles, templates, noscript, and inline SVG blocks
 * so HTML tag checks never match Next.js RSC payloads or CSS/JS literals.
 * @param {string} html
 * @returns {string}
 */
function stripNonContentHtml(html) {
  return html
    .replace(/<!--[\s\S]*?-->/g, "")
    .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, "")
    .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, "")
    .replace(/<noscript\b[^>]*>[\s\S]*?<\/noscript>/gi, "")
    .replace(/<template\b[^>]*>[\s\S]*?<\/template>/gi, "")
    .replace(/<svg\b[^>]*>[\s\S]*?<\/svg>/gi, "");
}

/**
 * Parses RFC 9309 robots.txt content and evaluates bot access to `/`.
 * Distinguishes `explicit_allow`, `wildcard_allow`, and `disallowed`.
 * @param {string} rawText
 */
export function parseRobotsTxt(rawText) {
  const lines = String(rawText || "").split(/\r?\n/);
  const groups = [];
  const sitemaps = [];
  let currentGroup = null;
  let seenRuleInCurrentGroup = false;

  for (const rawLine of lines) {
    const cleanLine = rawLine.replace(/#.*$/, "").trim();
    if (!cleanLine) {
      if (currentGroup && seenRuleInCurrentGroup) {
        currentGroup = null;
        seenRuleInCurrentGroup = false;
      }
      continue;
    }

    const colonIdx = cleanLine.indexOf(":");
    if (colonIdx === -1) continue;

    const field = cleanLine.slice(0, colonIdx).trim().toLowerCase();
    const value = cleanLine.slice(colonIdx + 1).trim();

    if (field === "sitemap") {
      if (value) sitemaps.push(value);
      continue;
    }

    if (field === "user-agent") {
      if (!currentGroup || seenRuleInCurrentGroup) {
        currentGroup = { agents: [], rules: [] };
        groups.push(currentGroup);
        seenRuleInCurrentGroup = false;
      }
      if (value) currentGroup.agents.push(value.toLowerCase());
      continue;
    }

    if (field === "allow" || field === "disallow") {
      if (!currentGroup) {
        currentGroup = { agents: ["*"], rules: [] };
        groups.push(currentGroup);
      }
      seenRuleInCurrentGroup = true;
      currentGroup.rules.push({ type: field, path: value });
      continue;
    }

    if (currentGroup) {
      seenRuleInCurrentGroup = true;
    }
  }

  function doesPatternMatchPath(pattern, targetPath) {
    if (!pattern) return false;
    let regexStr = "^";
    for (let i = 0; i < pattern.length; i += 1) {
      const ch = pattern[i];
      if (ch === "*") {
        regexStr += ".*";
      } else if (ch === "$" && i === pattern.length - 1) {
        regexStr += "$";
      } else {
        regexStr += ch.replace(/[.+?^${}()|[\]\\]/g, "\\$&");
      }
    }
    try {
      return new RegExp(regexStr).test(targetPath);
    } catch {
      return targetPath.startsWith(pattern);
    }
  }

  function evaluateRulesForRoot(rules) {
    let bestRule = null;
    let bestLen = -1;
    for (const rule of rules) {
      if (!rule.path) continue; // Empty Disallow means allow everything
      if (doesPatternMatchPath(rule.path, "/")) {
        const len = rule.path.length;
        if (len > bestLen || (len === bestLen && rule.type === "allow")) {
          bestRule = rule;
          bestLen = len;
        }
      }
    }
    if (!bestRule) {
      return { allowed: true, matchedRule: null };
    }
    return {
      allowed: bestRule.type !== "disallow",
      matchedRule: `${bestRule.type === "allow" ? "Allow" : "Disallow"}: ${bestRule.path}`,
    };
  }

  const wildcardGroups = groups.filter((g) => g.agents.includes("*"));
  const wildcardRules = wildcardGroups.flatMap((g) => g.rules);

  const botEvaluations = {};
  for (const bot of AI_SEARCH_BOTS) {
    const botLower = bot.toLowerCase();
    const specificGroups = groups.filter((g) =>
      g.agents.some(
        (ua) =>
          ua === botLower ||
          (botLower === "yandexbot" && ua === "yandex") ||
          (ua !== "*" && botLower.startsWith(ua) && ua.length >= 5)
      )
    );

    if (specificGroups.length > 0) {
      const combinedRules = specificGroups.flatMap((g) => g.rules);
      const outcome = evaluateRulesForRoot(combinedRules);
      botEvaluations[bot] = {
        bot,
        status: outcome.allowed ? "explicit_allow" : "disallowed",
        allowed: outcome.allowed,
        matchedGroup: specificGroups.flatMap((g) => g.agents).join(", "),
        matchedRule: outcome.matchedRule || "Allow (implicit in dedicated group)",
      };
    } else if (wildcardGroups.length > 0) {
      const outcome = evaluateRulesForRoot(wildcardRules);
      botEvaluations[bot] = {
        bot,
        status: outcome.allowed ? "wildcard_allow" : "disallowed",
        allowed: outcome.allowed,
        matchedGroup: "*",
        matchedRule: outcome.matchedRule || "Allow (implicit via *)",
      };
    } else {
      botEvaluations[bot] = {
        bot,
        status: "wildcard_allow",
        allowed: true,
        matchedGroup: "(default)",
        matchedRule: "No blocking directives",
      };
    }
  }

  return {
    sitemaps,
    groupsCount: groups.length,
    bots: botEvaluations,
  };
}

/**
 * Maps a Schema.org `@type` string to one of the 7 core MRM entity families if applicable.
 * @param {string} rawType
 * @returns {string | null}
 */
function mapToCoreEntityFamily(rawType) {
  const clean = String(rawType).replace(/^https?:\/\/schema\.org\//i, "").trim();
  if (!clean) return null;
  if (CORE_SCHEMA_TYPES.includes(clean)) return clean;
  if (/Organization$|Corporation$|LocalBusiness$/i.test(clean)) return "Organization";
  if (/Article$|BlogPosting$/i.test(clean)) return "Article";
  if (/Application$/i.test(clean)) return "SoftwareApplication";
  return null;
}

/**
 * Extracts and validates all `<script type="application/ld+json">` blocks in HTML.
 * @param {string} html
 * @param {string} targetOrigin
 */
export function extractJsonLd(html, targetOrigin) {
  const scriptRegex = /<script\b([^>]*)>([\s\S]*?)<\/script>/gi;
  const blocks = [];
  const parseErrors = [];

  for (const match of String(html || "").matchAll(scriptRegex)) {
    const attrs = parseHtmlAttributes(match[1] || "");
    const typeAttr = (attrs.type || "").toLowerCase().split(";")[0].trim();
    if (typeAttr !== "application/ld+json") continue;

    const rawJson = (match[2] || "").trim();
    if (!rawJson) {
      parseErrors.push("Empty <script type=\"application/ld+json\"> block.");
      continue;
    }

    try {
      const parsed = JSON.parse(rawJson);
      blocks.push(parsed);
    } catch (err) {
      parseErrors.push(err instanceof Error ? err.message : String(err));
    }
  }

  let hasExplicitGraph = false;
  let typedEntityCount = 0;
  const allTypes = new Set();
  const coreTypes = new Set();
  const entityIds = new Set();
  const sameAsUrls = new Set();
  const externalSameAsUrls = new Set();

  let targetHost = "";
  try {
    targetHost = new URL(targetOrigin).hostname.toLowerCase();
  } catch {
    targetHost = "";
  }

  function walk(node) {
    if (!node || typeof node !== "object") return;
    if (Array.isArray(node)) {
      for (const item of node) walk(item);
      return;
    }

    if (Array.isArray(node["@graph"])) {
      hasExplicitGraph = true;
    }

    const rawType = node["@type"];
    if (rawType) {
      typedEntityCount += 1;
      const typesList = Array.isArray(rawType) ? rawType : [rawType];
      for (const t of typesList) {
        if (typeof t === "string" && t.trim()) {
          const cleanT = t.replace(/^https?:\/\/schema\.org\//i, "").trim();
          allTypes.add(cleanT);
          const core = mapToCoreEntityFamily(cleanT);
          if (core) coreTypes.add(core);
        }
      }
    }

    if (typeof node["@id"] === "string" && node["@id"].trim()) {
      const idVal = node["@id"].trim();
      if (/^(https?:\/\/|\/|#)/i.test(idVal)) {
        entityIds.add(idVal);
      }
    }

    if (node.sameAs) {
      const rawSameAs = Array.isArray(node.sameAs) ? node.sameAs : [node.sameAs];
      for (const candidate of rawSameAs) {
        if (typeof candidate === "string" && /^https?:\/\/\S+/i.test(candidate.trim())) {
          const cleanUrl = candidate.trim();
          sameAsUrls.add(cleanUrl);
          try {
            const parsedUrl = new URL(cleanUrl);
            if (!targetHost || parsedUrl.hostname.toLowerCase() !== targetHost) {
              externalSameAsUrls.add(cleanUrl);
            }
          } catch {
            // ignore malformed URL
          }
        }
      }
    }

    for (const value of Object.values(node)) {
      if (value && typeof value === "object") {
        walk(value);
      }
    }
  }

  for (const block of blocks) {
    walk(block);
  }

  return {
    totalBlocks: blocks.length + parseErrors.length,
    validBlocks: blocks.length,
    parseErrors,
    hasExplicitGraph,
    typedEntityCount,
    allTypes: [...allTypes],
    coreTypes: [...coreTypes],
    entityIds: [...entityIds],
    sameAs: [...sameAsUrls],
    externalSameAs: [...externalSameAsUrls],
  };
}

/**
 * Evaluates `/llms.txt` according to MRM v2.0 (< 32 KiB budget, H1, blockquote, markdown links).
 */
function evaluateLlmsTxt(llmsResult) {
  const maxScore = 25;
  const recommendations = [];

  if (!llmsResult.ok || llmsResult.status !== 200) {
    recommendations.push(
      `Publish /llms.txt returning HTTP 200 (text/plain or text/markdown, < 32 KiB) as the AI index entry point (${MRM_SPEC_URL}).`
    );
    return {
      id: "llms-txt",
      title: "/llms.txt Index & 32 KiB Context Budget",
      score: 0,
      maxScore,
      status: "fail",
      summary: llmsResult.error
        ? `Fetch error: ${llmsResult.error}`
        : `HTTP ${llmsResult.status} (expected 200)`,
      details: {
        status: llmsResult.status,
        contentType: llmsResult.contentType,
        byteLength: 0,
        maxBytes: LLMS_TXT_MAX_BYTES,
        withinByteBudget: false,
        hasH1: false,
        hasBlockquote: false,
        markdownLinksCount: 0,
      },
      recommendations,
    };
  }

  let score = 6; // HTTP 200
  const ct = (llmsResult.contentType || "").toLowerCase();
  const validContentType = ct.includes("text/plain") || ct.includes("text/markdown");
  if (validContentType) {
    score += 3;
  } else {
    recommendations.push(
      `Serve /llms.txt with Content-Type: text/plain; charset=utf-8 or text/markdown (received "${llmsResult.contentType || "unknown"}").`
    );
  }

  const text = llmsResult.body || "";
  const byteLength = Buffer.byteLength(text, "utf8");
  const withinByteBudget = byteLength > 0 && byteLength < LLMS_TXT_MAX_BYTES;
  if (withinByteBudget) {
    score += 7;
  } else if (byteLength >= LLMS_TXT_MAX_BYTES) {
    recommendations.push(
      `Reduce /llms.txt from ${byteLength} bytes to strictly < ${LLMS_TXT_MAX_BYTES} bytes (32 KiB MRM v2.0 budget) so LLM agents do not truncate the index; move full text to /llms-full.txt and .md twins (${MRM_SPEC_URL}).`
    );
  } else {
    recommendations.push(`Populate /llms.txt with non-empty MRM v2.0 markdown index content.`);
  }

  let inFence = false;
  let hasH1 = false;
  let hasBlockquote = false;
  for (const rawLine of text.split(/\r?\n/)) {
    const trimmed = rawLine.trim();
    if (trimmed.startsWith("```")) {
      inFence = !inFence;
      continue;
    }
    if (inFence) continue;
    if (!hasH1 && /^#\s+\S+/.test(trimmed)) hasH1 = true;
    if (!hasBlockquote && /^>\s+\S+/.test(trimmed)) hasBlockquote = true;
  }

  if (hasH1) {
    score += 3;
  } else {
    recommendations.push("Add a single top-level H1 (`# Brand / Canonical Entity`) at the top of /llms.txt.");
  }

  if (hasBlockquote) {
    score += 3;
  } else {
    recommendations.push(
      "Add a concise blockquote summary (`> ...`) under H1 in /llms.txt defining canonical scope and authority."
    );
  }

  const linkMatches = [...text.matchAll(/(?<!!)\[([^\]]+)\]\((https?:\/\/[^\s)]+|\/[^\s)]+)\)/g)];
  const markdownLinksCount = linkMatches.length;
  const absoluteLinksCount = linkMatches.filter((m) => /^https?:\/\//i.test(m[2])).length;

  if (markdownLinksCount >= 3) {
    score += 3;
  } else if (markdownLinksCount >= 1) {
    score += 1;
    recommendations.push(
      `Expand /llms.txt navigation links (found ${markdownLinksCount}; MRM v2.0 recommends >= 3 structured canonical markdown links).`
    );
  } else {
    recommendations.push(
      `Include structured markdown links (\`[Title](https://...)\`) in /llms.txt pointing to canonical pages and .md twins.`
    );
  }

  const status = score === maxScore ? "pass" : score >= 15 ? "warn" : "fail";
  return {
    id: "llms-txt",
    title: "/llms.txt Index & 32 KiB Context Budget",
    score,
    maxScore,
    status,
    summary: `HTTP 200 · ${byteLength.toLocaleString("en-US")} B / ${LLMS_TXT_MAX_BYTES.toLocaleString("en-US")} B · H1:${hasH1 ? "yes" : "no"} · Quote:${hasBlockquote ? "yes" : "no"} · Links:${markdownLinksCount}`,
    details: {
      status: llmsResult.status,
      contentType: llmsResult.contentType,
      validContentType,
      byteLength,
      maxBytes: LLMS_TXT_MAX_BYTES,
      withinByteBudget,
      hasH1,
      hasBlockquote,
      markdownLinksCount,
      absoluteLinksCount,
    },
    recommendations,
  };
}

/**
 * Evaluates `/llms-full.txt` and Markdown twins (`<link rel="alternate" type="text/markdown">` / `.md` URLs).
 */
function evaluateMarkdownTwins(llmsFullResult, htmlText, llmsText) {
  const maxScore = 15;
  const recommendations = [];

  const fullCt = (llmsFullResult.contentType || "").toLowerCase();
  const hasLlmsFull =
    llmsFullResult.ok &&
    (llmsFullResult.status === 200 || llmsFullResult.status === 206) &&
    !fullCt.includes("text/html");

  const cleanedHtml = stripNonContentHtml(htmlText || "");
  const alternateMarkdownHrefs = [];
  for (const match of cleanedHtml.matchAll(/<link\b([^>]*)>/gi)) {
    const attrs = parseHtmlAttributes(match[1] || "");
    const relTokens = (attrs.rel || "").toLowerCase().split(/\s+/);
    const typeVal = (attrs.type || "").toLowerCase().split(";")[0].trim();
    if (relTokens.includes("alternate") && (typeVal === "text/markdown" || typeVal === "text/x-markdown")) {
      if (attrs.href) alternateMarkdownHrefs.push(attrs.href);
    }
  }

  const mdUrlSet = new Set(alternateMarkdownHrefs);
  const mdLinkRegex = /(?:https?:\/\/[^\s)"'<>]+|\/[a-zA-Z0-9._/-]+)\.md(?=[#?\s)"'<>]|$)/gi;
  for (const m of String(llmsText || "").matchAll(mdLinkRegex)) {
    mdUrlSet.add(m[0]);
  }
  for (const m of cleanedHtml.matchAll(/<a\b([^>]*)>/gi)) {
    const attrs = parseHtmlAttributes(m[1] || "");
    if (attrs.href && /\.md(?:[#?].*)?$/i.test(attrs.href)) {
      mdUrlSet.add(attrs.href);
    }
  }

  const mdTwinReferences = [...mdUrlSet];
  const hasMarkdownTwins = alternateMarkdownHrefs.length > 0 || mdTwinReferences.length > 0;

  let score = 0;
  if (hasLlmsFull) {
    score += 8;
  } else {
    recommendations.push(
      `Expose /llms-full.txt (HTTP 200, text/plain or text/markdown) for deep RAG ingestion alongside the <32 KiB /llms.txt index (${MRM_SPEC_URL}).`
    );
  }

  if (hasMarkdownTwins) {
    score += 7;
  } else {
    recommendations.push(
      `Publish clean Markdown twins (.md URLs in /llms.txt and <link rel="alternate" type="text/markdown" href="..."> in HTML) so agents read zero-noise prose (${MRM_SPEC_DETAIL_URL}).`
    );
  }

  const status = score === maxScore ? "pass" : score >= 7 ? "warn" : "fail";
  return {
    id: "markdown-twins",
    title: "/llms-full.txt Corpus & Markdown Twins",
    score,
    maxScore,
    status,
    summary: `llms-full.txt:${hasLlmsFull ? "HTTP 200" : "missing"} · <link rel=alternate markdown>:${alternateMarkdownHrefs.length} · .md twins:${mdTwinReferences.length}`,
    details: {
      llmsFullStatus: llmsFullResult.status,
      llmsFullContentType: llmsFullResult.contentType,
      llmsFullContentLength: llmsFullResult.contentLength,
      hasLlmsFull,
      alternateMarkdownLinks: alternateMarkdownHrefs,
      mdTwinReferences: mdTwinReferences.slice(0, 25),
      mdTwinCount: mdTwinReferences.length,
    },
    recommendations,
  };
}

/**
 * Evaluates `/robots.txt` for Sitemap declaration and AI Search / Citation crawler permissions.
 */
function evaluateRobotsTxt(robotsResult) {
  const maxScore = 20;
  const recommendations = [];

  const ct = (robotsResult.contentType || "").toLowerCase();
  if (!robotsResult.ok || robotsResult.status !== 200 || ct.includes("text/html")) {
    recommendations.push(
      `Publish /robots.txt (HTTP 200, text/plain) with Sitemap: declaration and explicit/wildcard Allow rules for AI search bots (${MRM_SPEC_URL}).`
    );
    return {
      id: "robots-txt",
      title: "/robots.txt AI-Search & Crawler Access",
      score: 0,
      maxScore,
      status: "fail",
      summary: robotsResult.error
        ? `Fetch error: ${robotsResult.error}`
        : `HTTP ${robotsResult.status} (missing valid text/plain robots.txt)`,
      details: {
        status: robotsResult.status,
        sitemaps: [],
        allowedBotsCount: 0,
        totalBotsChecked: AI_SEARCH_BOTS.length,
        bots: {},
      },
      recommendations,
    };
  }

  let score = 4; // Valid HTTP 200 robots.txt
  const parsed = parseRobotsTxt(robotsResult.body || "");

  if (parsed.sitemaps.length > 0) {
    score += 4;
  } else {
    recommendations.push("Declare at least one `Sitemap: https://.../sitemap.xml` directive in /robots.txt.");
  }

  const botEntries = Object.values(parsed.bots);
  const allowedBots = botEntries.filter((b) => b.allowed);
  const blockedBots = botEntries.filter((b) => !b.allowed);
  const explicitAllowBots = botEntries.filter((b) => b.status === "explicit_allow");
  const wildcardAllowBots = botEntries.filter((b) => b.status === "wildcard_allow");

  score += Math.round((allowedBots.length / AI_SEARCH_BOTS.length) * 12);

  if (blockedBots.length > 0) {
    const blockedNames = blockedBots.map((b) => b.bot).join(", ");
    recommendations.push(
      `Unblock AI search & citation crawlers in /robots.txt (currently disallowed: ${blockedNames}). Blocking OAI-SearchBot, PerplexityBot, Claude-SearchBot, or Googlebot suppresses GEO citations (${MRM_SPEC_URL}).`
    );
  }

  const status = score === maxScore ? "pass" : score >= 14 ? "warn" : "fail";
  return {
    id: "robots-txt",
    title: "/robots.txt AI-Search & Crawler Access",
    score,
    maxScore,
    status,
    summary: `HTTP 200 · Sitemaps:${parsed.sitemaps.length} · Allowed:${allowedBots.length}/${AI_SEARCH_BOTS.length} (explicit:${explicitAllowBots.length}, wildcard:${wildcardAllowBots.length}, blocked:${blockedBots.length})`,
    details: {
      status: robotsResult.status,
      sitemaps: parsed.sitemaps,
      allowedBotsCount: allowedBots.length,
      explicitAllowCount: explicitAllowBots.length,
      wildcardAllowCount: wildcardAllowBots.length,
      blockedBots: blockedBots.map((b) => b.bot),
      totalBotsChecked: AI_SEARCH_BOTS.length,
      bots: parsed.bots,
    },
    recommendations,
  };
}

/**
 * Evaluates JSON-LD `@graph` entity linkage, `@id` anchors, and `sameAs` external verification links.
 */
function evaluateJsonLd(htmlText, targetOrigin) {
  const maxScore = 25;
  const recommendations = [];
  const extracted = extractJsonLd(htmlText || "", targetOrigin);

  if (extracted.validBlocks === 0) {
    if (extracted.parseErrors.length > 0) {
      recommendations.push(
        `Fix malformed JSON syntax inside <script type="application/ld+json"> (${extracted.parseErrors[0]}).`
      );
    } else {
      recommendations.push(
        `Embed Schema.org JSON-LD (<script type="application/ld+json">) with @graph entity linkage, @id anchors, and external sameAs proofs (${MRM_SPEC_DETAIL_URL}).`
      );
    }
    return {
      id: "json-ld",
      title: "JSON-LD @graph Entity & sameAs Proof Linkage",
      score: 0,
      maxScore,
      status: "fail",
      summary:
        extracted.parseErrors.length > 0
          ? `0 valid blocks (${extracted.parseErrors.length} JSON syntax error)`
          : "No <script type=\"application/ld+json\"> found",
      details: extracted,
      recommendations,
    };
  }

  let score = 0;
  if (extracted.parseErrors.length === 0) {
    score += 6;
  } else {
    score += 2;
    recommendations.push(
      `Fix ${extracted.parseErrors.length} broken JSON-LD script block(s): ${extracted.parseErrors[0]}.`
    );
  }

  if (extracted.hasExplicitGraph || extracted.typedEntityCount >= 2) {
    score += 5;
  } else if (extracted.typedEntityCount === 1) {
    score += 2;
    recommendations.push(
      `Link multiple entities via a JSON-LD "@graph" array (e.g., Organization/Person + WebSite + Article/SoftwareApplication) using shared @id URIs (${MRM_SPEC_DETAIL_URL}).`
    );
  } else {
    recommendations.push(`Declare explicit "@type" entities inside JSON-LD "@graph".`);
  }

  if (extracted.coreTypes.length >= 2) {
    score += 6;
  } else if (extracted.coreTypes.length === 1) {
    score += 3;
    recommendations.push(
      `Add complementary Schema.org entities (found only ${extracted.coreTypes[0]}; combine with WebSite, Organization, Person, Article, or SoftwareApplication).`
    );
  } else {
    recommendations.push(
      `Include core Schema.org types (${CORE_SCHEMA_TYPES.join(", ")}) in JSON-LD.`
    );
  }

  if (extracted.entityIds.length >= 1) {
    score += 4;
  } else {
    recommendations.push(
      `Assign stable canonical "@id" anchors (e.g., "${targetOrigin}/#organization" or "${targetOrigin}/#person") to JSON-LD entities.`
    );
  }

  if (extracted.externalSameAs.length >= 1) {
    score += 4;
  } else {
    recommendations.push(
      `Add external "sameAs" verification URLs (GitHub, media profiles, Wikidata, npm/PyPI, registries) to Person/Organization JSON-LD (${MRM_SPEC_URL}).`
    );
  }

  const status = score === maxScore ? "pass" : score >= 16 ? "warn" : "fail";
  return {
    id: "json-ld",
    title: "JSON-LD @graph Entity & sameAs Proof Linkage",
    score,
    maxScore,
    status,
    summary: `Blocks:${extracted.validBlocks} · @graph:${extracted.hasExplicitGraph ? "yes" : `linked(${extracted.typedEntityCount})`} · Types:[${extracted.coreTypes.join(", ") || "none"}] · @id:${extracted.entityIds.length} · sameAs:${extracted.externalSameAs.length}`,
    details: extracted,
    recommendations,
  };
}

/**
 * Evaluates Canonical & Indexability Hygiene on the target page.
 */
function evaluateCanonicalHygiene(pageResult, targetUrlObj) {
  const maxScore = 15;
  const recommendations = [];

  if (!pageResult.ok || pageResult.status !== 200) {
    recommendations.push(
      `Ensure target URL ${targetUrlObj.href} returns HTTP 200 without redirect loops or server errors.`
    );
    return {
      id: "canonical-hygiene",
      title: "Canonical, Metadata & Indexability Hygiene",
      score: 0,
      maxScore,
      status: "fail",
      summary: pageResult.error
        ? `Fetch error: ${pageResult.error}`
        : `HTTP ${pageResult.status} (expected 200)`,
      details: {
        status: pageResult.status,
        title: null,
        hasDescription: false,
        canonical: null,
        canonicalMatchesOrigin: false,
        h1Count: 0,
        hasNoindex: false,
      },
      recommendations,
    };
  }

  let score = 3; // HTTP 200
  const cleaned = stripNonContentHtml(pageResult.body || "");

  const titleMatch = cleaned.match(/<title\b[^>]*>([\s\S]*?)<\/title>/i);
  const title = titleMatch ? titleMatch[1].replace(/\s+/g, " ").trim() : "";

  let description = "";
  const robotsDirectives = [];
  if (pageResult.xRobotsTag) {
    robotsDirectives.push(pageResult.xRobotsTag.toLowerCase());
  }

  for (const match of cleaned.matchAll(/<meta\b([^>]*)>/gi)) {
    const attrs = parseHtmlAttributes(match[1] || "");
    const name = (attrs.name || "").toLowerCase();
    const content = (attrs.content || "").trim();
    if (name === "description" && content && !description) {
      description = content;
    }
    if ((name === "robots" || name === "googlebot" || name === "yandex") && content) {
      robotsDirectives.push(content.toLowerCase());
    }
  }

  if (title) {
    score += 1;
  } else {
    recommendations.push("Add a descriptive non-empty <title> element.");
  }

  if (description) {
    score += 2;
  } else {
    recommendations.push("Add a concise <meta name=\"description\" content=\"...\"> summarizing entity facts.");
  }

  let canonicalHref = "";
  for (const match of cleaned.matchAll(/<link\b([^>]*)>/gi)) {
    const attrs = parseHtmlAttributes(match[1] || "");
    const relTokens = (attrs.rel || "").toLowerCase().split(/\s+/);
    if (relTokens.includes("canonical") && attrs.href) {
      canonicalHref = attrs.href.trim();
      break;
    }
  }

  let canonicalMatchesOrigin = false;
  if (canonicalHref) {
    try {
      const resolvedCanonical = new URL(canonicalHref, targetUrlObj.origin);
      canonicalMatchesOrigin = resolvedCanonical.origin === targetUrlObj.origin;
    } catch {
      canonicalMatchesOrigin = false;
    }
  }

  if (canonicalHref && canonicalMatchesOrigin) {
    score += 3;
  } else if (canonicalHref) {
    score += 1;
    recommendations.push(
      `Verify <link rel="canonical" href="${canonicalHref}"> — its origin differs from ${targetUrlObj.origin}.`
    );
  } else {
    recommendations.push(
      `Declare an explicit <link rel="canonical" href="${targetUrlObj.href}"> matching ${targetUrlObj.origin}.`
    );
  }

  const h1Matches = [...cleaned.matchAll(/<h1\b[^>]*>([\s\S]*?)<\/h1>/gi)];
  const h1Count = h1Matches.length;
  if (h1Count === 1) {
    score += 3;
  } else if (h1Count > 1) {
    score += 1;
    recommendations.push(`Keep exactly one primary <h1> per document (found ${h1Count}).`);
  } else {
    recommendations.push("Include a single primary <h1> heading matching the page entity.");
  }

  const hasNoindex = robotsDirectives.some((d) => /\bnoindex\b/i.test(d));
  if (!hasNoindex) {
    score += 3;
  } else {
    recommendations.push(
      "Remove accidental `noindex` from <meta name=\"robots\"> or `X-Robots-Tag` HTTP header on public canonical pages."
    );
  }

  const status = score === maxScore ? "pass" : score >= 10 ? "warn" : "fail";
  return {
    id: "canonical-hygiene",
    title: "Canonical, Metadata & Indexability Hygiene",
    score,
    maxScore,
    status,
    summary: `HTTP 200 · Title:${title ? "yes" : "no"} · Desc:${description ? "yes" : "no"} · Canonical:${canonicalMatchesOrigin ? "match" : canonicalHref ? "cross-origin" : "missing"} · H1:${h1Count} · Indexable:${!hasNoindex ? "yes" : "NOINDEX"}`,
    details: {
      status: pageResult.status,
      title: title || null,
      descriptionLength: description.length,
      hasDescription: Boolean(description),
      canonical: canonicalHref || null,
      canonicalMatchesOrigin,
      h1Count,
      hasNoindex,
      xRobotsTag: pageResult.xRobotsTag || null,
    },
    recommendations,
  };
}

/**
 * Safely fetches a text resource and returns normalized metadata without throwing.
 */
async function safeFetchText(url, options) {
  try {
    const res = await fetchWithTimeout(url, options);
    const body = await res.text();
    return {
      ok: true,
      status: res.status,
      finalUrl: res.url || url,
      contentType: res.headers.get("content-type") || "",
      xRobotsTag: res.headers.get("x-robots-tag") || "",
      body,
      error: null,
    };
  } catch (err) {
    return {
      ok: false,
      status: 0,
      finalUrl: url,
      contentType: "",
      xRobotsTag: "",
      body: "",
      error: err instanceof Error ? err.message : String(err),
    };
  }
}

/**
 * Safely probes `/llms-full.txt` via HEAD (with lightweight Range GET fallback)
 * so multi-megabyte corpora do not stall CLI runs.
 */
async function safeProbeLlmsFull(url, options) {
  try {
    let res = await fetchWithTimeout(url, { ...options, method: "HEAD" });
    if (res.status === 405 || res.status === 501) {
      res = await fetchWithTimeout(url, {
        ...options,
        method: "GET",
        headers: { Range: "bytes=0-1023" },
      });
      if (res.body && typeof res.body.cancel === "function") {
        await res.body.cancel().catch(() => {});
      }
    }
    const rawLen = res.headers.get("content-length");
    return {
      ok: true,
      status: res.status,
      contentType: res.headers.get("content-type") || "",
      contentLength: rawLen ? Number(rawLen) : null,
      error: null,
    };
  } catch (err) {
    return {
      ok: false,
      status: 0,
      contentType: "",
      contentLength: null,
      error: err instanceof Error ? err.message : String(err),
    };
  }
}

/**
 * Audits a website against Valery Kurzemnek's Machine-Readable Marketing (MRM v2.0) standard.
 *
 * @param {string} targetUrl - Website or page URL to audit (e.g., "https://kurzemnek.ru").
 * @param {object} [options]
 * @param {number} [options.timeout=15000] - Per-request timeout in milliseconds.
 * @param {typeof fetch} [options.fetchImpl] - Custom fetch implementation for testing.
 * @returns {Promise<{
 *   standard: string,
 *   standardUrl: string,
 *   specificationUrl: string,
 *   targetUrl: string,
 *   origin: string,
 *   auditedAt: string,
 *   durationMs: number,
 *   score: number,
 *   maxScore: number,
 *   grade: "A+" | "A" | "B" | "C" | "D" | "F",
 *   checks: Array<object>,
 *   recommendations: Array<string>
 * }>}
 */
export async function auditSite(targetUrl, options = {}) {
  const startedAt = Date.now();
  const parsedUrl = normalizeTargetUrl(targetUrl);
  const timeout = Number.isFinite(options.timeout) && options.timeout > 0 ? Number(options.timeout) : 15000;
  const fetchImpl = options.fetchImpl || globalThis.fetch;

  if (typeof fetchImpl !== "function") {
    throw new Error("Global fetch is unavailable. Node.js >= 18.0.0 is required.");
  }

  const origin = parsedUrl.origin;
  const reqOpts = { timeout, fetchImpl };

  const [pageResult, llmsResult, llmsFullResult, robotsResult] = await Promise.all([
    safeFetchText(parsedUrl.href, {
      ...reqOpts,
      headers: { Accept: "text/html,application/xhtml+xml,*/*;q=0.8" },
    }),
    safeFetchText(`${origin}/llms.txt`, {
      ...reqOpts,
      headers: { Accept: "text/plain,text/markdown,*/*;q=0.8" },
    }),
    safeProbeLlmsFull(`${origin}/llms-full.txt`, reqOpts),
    safeFetchText(`${origin}/robots.txt`, {
      ...reqOpts,
      headers: { Accept: "text/plain,*/*;q=0.8" },
    }),
  ]);

  const checks = [
    evaluateLlmsTxt(llmsResult),
    evaluateMarkdownTwins(llmsFullResult, pageResult.body, llmsResult.body),
    evaluateRobotsTxt(robotsResult),
    evaluateJsonLd(pageResult.body, origin),
    evaluateCanonicalHygiene(pageResult, parsedUrl),
  ];

  const score = checks.reduce((sum, item) => sum + item.score, 0);
  const maxScore = checks.reduce((sum, item) => sum + item.maxScore, 0);
  const grade = computeGrade(score);
  const recommendations = checks.flatMap((c) => c.recommendations);

  return {
    standard: `Machine-Readable Marketing (MRM v${MRM_STANDARD_VERSION})`,
    standardUrl: MRM_SPEC_URL,
    specificationUrl: MRM_SPEC_DETAIL_URL,
    targetUrl: parsedUrl.href,
    origin,
    auditedAt: new Date().toISOString(),
    durationMs: Date.now() - startedAt,
    score,
    maxScore,
    grade,
    checks,
    recommendations,
  };
}

export default {
  auditSite,
  parseRobotsTxt,
  extractJsonLd,
  computeGrade,
  normalizeTargetUrl,
  MRM_STANDARD_VERSION,
  LLMS_TXT_MAX_BYTES,
  AI_SEARCH_BOTS,
};
