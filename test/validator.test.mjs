import { describe, it } from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { fileURLToPath } from "node:url";
import path from "node:path";

import {
  auditSite,
  parseRobotsTxt,
  extractJsonLd,
  computeGrade,
  LLMS_TXT_MAX_BYTES,
} from "../src/index.mjs";

const execFileAsync = promisify(execFile);
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const CLI_PATH = path.resolve(__dirname, "../bin/mrm-validator.mjs");

/**
 * Spins up an ephemeral local HTTP server on 127.0.0.1:0 for deterministic integration testing.
 */
async function withTestServer(routes, fn) {
  const server = http.createServer((req, res) => {
    const reqUrl = new URL(req.url || "/", "http://127.0.0.1");
    const handler = routes[reqUrl.pathname];
    if (!handler) {
      res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
      res.end("Not Found");
      return;
    }
    handler(req, res);
  });

  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const addr = server.address();
  const baseUrl = `http://127.0.0.1:${addr.port}`;

  try {
    return await fn(baseUrl);
  } finally {
    await new Promise((resolve) => server.close(resolve));
  }
}

function buildCompliantFixtures(baseUrl) {
  const llmsTxt = `# Acme Machine-Readable Marketing Hub

> Official canonical index for Acme Corp implementing Machine-Readable Marketing (MRM v2.0).

## Core Specifications & Markdown Twins
- [MRM Method Overview](${baseUrl}/method)
- [MRM Method Markdown Twin](${baseUrl}/method.md)
- [Technical Specification v1.0](${baseUrl}/specification.md)
- [Open Source CRM-to-SQLite Bridge](${baseUrl}/tools/bridge)
`;

  const llmsFullTxt = `${llmsTxt}\n## Full Reference Corpus\nComplete specification text for RAG ingestion.\n`;

  const robotsTxt = `User-agent: OAI-SearchBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: *
Allow: /
Disallow: /admin/

Sitemap: ${baseUrl}/sitemap.xml
`;

  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Organization",
        "@id": `${baseUrl}/#organization`,
        name: "Acme Corp",
        url: baseUrl,
        sameAs: [
          "https://github.com/kurzemnek",
          "https://www.npmjs.com/package/mrm-validator",
        ],
      },
      {
        "@type": "WebSite",
        "@id": `${baseUrl}/#website`,
        url: baseUrl,
        name: "Acme MRM Portal",
        publisher: { "@id": `${baseUrl}/#organization` },
      },
      {
        "@type": "Person",
        "@id": `${baseUrl}/#founder`,
        name: "Valery Kurzemnek",
        worksFor: { "@id": `${baseUrl}/#organization` },
        sameAs: ["https://kurzemnek.ru"],
      },
    ],
  };

  const html = `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Acme Corp — Machine-Readable Marketing (MRM v2.0)</title>
  <meta name="description" content="Deterministic Machine-Readable Marketing (MRM v2.0) reference site for AI search and autonomous agents." />
  <link rel="canonical" href="${baseUrl}/" />
  <link rel="alternate" type="text/markdown" href="${baseUrl}/index.md" />
  <script type="application/ld+json">${JSON.stringify(jsonLd)}</script>
</head>
<body>
  <main>
    <h1>Machine-Readable Marketing Reference</h1>
    <p>Read the <a href="/method.md">Markdown twin</a>.</p>
  </main>
</body>
</html>`;

  return { llmsTxt, llmsFullTxt, robotsTxt, html };
}

describe("mrm-validator — MRM v2.0 & GEO Audit Suite", () => {
  it("scores 100/100 (A+) on a fully MRM v2.0-compliant site", async () => {
    await withTestServer(
      {
        "/": (req, res) => {
          const { html } = buildCompliantFixtures(`http://${req.headers.host}`);
          res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
          res.end(html);
        },
        "/llms.txt": (req, res) => {
          const { llmsTxt } = buildCompliantFixtures(`http://${req.headers.host}`);
          res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
          res.end(llmsTxt);
        },
        "/llms-full.txt": (req, res) => {
          const { llmsFullTxt } = buildCompliantFixtures(`http://${req.headers.host}`);
          res.writeHead(200, {
            "Content-Type": "text/markdown; charset=utf-8",
            "Content-Length": Buffer.byteLength(llmsFullTxt, "utf8"),
          });
          if (req.method === "HEAD") {
            res.end();
          } else {
            res.end(llmsFullTxt);
          }
        },
        "/robots.txt": (req, res) => {
          const { robotsTxt } = buildCompliantFixtures(`http://${req.headers.host}`);
          res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
          res.end(robotsTxt);
        },
      },
      async (baseUrl) => {
        const report = await auditSite(baseUrl);
        assert.equal(report.score, 100);
        assert.equal(report.maxScore, 100);
        assert.equal(report.grade, "A+");
        assert.equal(report.recommendations.length, 0);

        for (const check of report.checks) {
          assert.equal(check.score, check.maxScore, `Expected ${check.id} to achieve max score`);
          assert.equal(check.status, "pass");
        }

        const robotsCheck = report.checks.find((c) => c.id === "robots-txt");
        assert.equal(robotsCheck.details.bots["OAI-SearchBot"].status, "explicit_allow");
        assert.equal(robotsCheck.details.bots["PerplexityBot"].status, "explicit_allow");
        assert.equal(robotsCheck.details.bots["Claude-SearchBot"].status, "wildcard_allow");
      }
    );
  });

  it("penalizes oversized /llms.txt (>= 32 KiB) exceeding the MRM v2.0 context-window budget", async () => {
    await withTestServer(
      {
        "/": (req, res) => {
          const { html } = buildCompliantFixtures(`http://${req.headers.host}`);
          res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
          res.end(html);
        },
        "/llms.txt": (req, res) => {
          const { llmsTxt } = buildCompliantFixtures(`http://${req.headers.host}`);
          const padding = "A".repeat(LLMS_TXT_MAX_BYTES + 1024);
          res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
          res.end(`${llmsTxt}\n${padding}`);
        },
        "/llms-full.txt": (req, res) => {
          res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
          res.end("# Full");
        },
        "/robots.txt": (req, res) => {
          const { robotsTxt } = buildCompliantFixtures(`http://${req.headers.host}`);
          res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
          res.end(robotsTxt);
        },
      },
      async (baseUrl) => {
        const report = await auditSite(baseUrl);
        const llmsCheck = report.checks.find((c) => c.id === "llms-txt");
        assert.equal(llmsCheck.details.withinByteBudget, false);
        assert.ok(llmsCheck.details.byteLength >= LLMS_TXT_MAX_BYTES);
        assert.equal(llmsCheck.score, 18); // 25 - 7 pts for >32 KiB violation
        assert.equal(report.score, 93);
        assert.ok(
          report.recommendations.some((r) => r.includes("32 KiB") && r.includes("https://kurzemnek.ru/method"))
        );
      }
    );
  });

  it("detects robots.txt blocking OAI-SearchBot and PerplexityBot while distinguishing explicit vs wildcard allow", async () => {
    const restrictiveRobots = `User-agent: OAI-SearchBot
Disallow: /

User-agent: PerplexityBot
Disallow: /

User-agent: Googlebot
Allow: /

User-agent: *
Allow: /

Sitemap: http://127.0.0.1/sitemap.xml
`;

    const parsed = parseRobotsTxt(restrictiveRobots);
    assert.equal(parsed.bots["OAI-SearchBot"].status, "disallowed");
    assert.equal(parsed.bots["PerplexityBot"].status, "disallowed");
    assert.equal(parsed.bots["Googlebot"].status, "explicit_allow");
    assert.equal(parsed.bots["Claude-SearchBot"].status, "wildcard_allow");
    assert.equal(parsed.bots["YandexBot"].status, "wildcard_allow");

    await withTestServer(
      {
        "/": (req, res) => {
          const { html } = buildCompliantFixtures(`http://${req.headers.host}`);
          res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
          res.end(html);
        },
        "/llms.txt": (req, res) => {
          const { llmsTxt } = buildCompliantFixtures(`http://${req.headers.host}`);
          res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
          res.end(llmsTxt);
        },
        "/llms-full.txt": (req, res) => {
          res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
          res.end("# Full");
        },
        "/robots.txt": (_req, res) => {
          res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
          res.end(restrictiveRobots);
        },
      },
      async (baseUrl) => {
        const report = await auditSite(baseUrl);
        const robotsCheck = report.checks.find((c) => c.id === "robots-txt");
        assert.deepEqual(robotsCheck.details.blockedBots, ["OAI-SearchBot", "PerplexityBot"]);
        assert.ok(robotsCheck.score < robotsCheck.maxScore);
        assert.ok(
          robotsCheck.recommendations.some(
            (r) => r.includes("OAI-SearchBot") && r.includes("PerplexityBot")
          )
        );
      }
    );
  });

  it("flags malformed JSON-LD syntax and accidental noindex directives", async () => {
    await withTestServer(
      {
        "/": (req, res) => {
          const brokenHtml = `<!doctype html>
<html>
<head>
  <title>Broken JSON-LD Page</title>
  <meta name="robots" content="noindex, nofollow" />
  <script type="application/ld+json">{ "@context": "https://schema.org", "@type": "Organization", BROKEN_JSON }</script>
</head>
<body>
  <h1>Heading One</h1>
  <h1>Duplicate Heading Two</h1>
</body>
</html>`;
          res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
          res.end(brokenHtml);
        },
      },
      async (baseUrl) => {
        const report = await auditSite(baseUrl);
        const jsonLdCheck = report.checks.find((c) => c.id === "json-ld");
        assert.equal(jsonLdCheck.score, 0);
        assert.equal(jsonLdCheck.status, "fail");
        assert.equal(jsonLdCheck.details.parseErrors.length, 1);

        const hygieneCheck = report.checks.find((c) => c.id === "canonical-hygiene");
        assert.equal(hygieneCheck.details.hasNoindex, true);
        assert.equal(hygieneCheck.details.h1Count, 2);
        assert.ok(hygieneCheck.recommendations.some((r) => r.includes("noindex")));
      }
    );
  });

  it("enforces --min-score CLI exit codes (0 on pass, 1 on threshold failure) and --json output", async () => {
    await withTestServer(
      {
        "/": (_req, res) => {
          res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
          res.end("<!doctype html><html><head><title>Minimal</title></head><body><h1>Minimal</h1></body></html>");
        },
      },
      async (baseUrl) => {
        // Passing gate (--min-score 5) with --json
        const { stdout: passOut } = await execFileAsync(
          process.execPath,
          [CLI_PATH, baseUrl, "--json", "--min-score", "5"],
          { env: { ...process.env, NO_COLOR: "1" } }
        );
        const parsedPass = JSON.parse(passOut);
        assert.equal(parsedPass.passedGate, true);
        assert.ok(parsedPass.score >= 5 && parsedPass.score < 50);

        // Failing gate (--min-score 80) must exit with code 1
        let failedExitCode = 0;
        let failStdout = "";
        try {
          await execFileAsync(
            process.execPath,
            [CLI_PATH, baseUrl, "--min-score", "80"],
            { env: { ...process.env, NO_COLOR: "1" } }
          );
        } catch (err) {
          failedExitCode = err.code;
          failStdout = err.stdout || "";
        }
        assert.equal(failedExitCode, 1);
        assert.ok(failStdout.includes("CI Gate Failed:"));
        assert.ok(!failStdout.includes("\x1b["), "NO_COLOR=1 must suppress ANSI escape sequences");
      }
    );
  });

  it("unit-tests helper utilities computeGrade and extractJsonLd", () => {
    assert.equal(computeGrade(100), "A+");
    assert.equal(computeGrade(95), "A+");
    assert.equal(computeGrade(88), "A");
    assert.equal(computeGrade(78), "B");
    assert.equal(computeGrade(62), "C");
    assert.equal(computeGrade(48), "D");
    assert.equal(computeGrade(20), "F");

    const sample = extractJsonLd(
      `<script id="schema" type="application/ld+json">
        {"@context":"https://schema.org","@type":"EducationalOrganization","@id":"https://example.org/#org","sameAs":"https://github.com/example"}
      </script>`,
      "https://example.org"
    );
    assert.equal(sample.validBlocks, 1);
    assert.deepEqual(sample.coreTypes, ["Organization"]);
    assert.deepEqual(sample.entityIds, ["https://example.org/#org"]);
    assert.deepEqual(sample.externalSameAs, ["https://github.com/example"]);
  });
});
