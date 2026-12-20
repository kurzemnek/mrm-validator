#!/usr/bin/env node

import { auditSite, MRM_STANDARD_VERSION, MRM_SPEC_URL } from "../src/index.mjs";

const PKG_VERSION = "1.0.0";

function createColors(enabled) {
  const wrap = (open, close) => (str) => (enabled ? `\x1b[${open}m${str}\x1b[${close}m` : String(str));
  return {
    bold: wrap("1", "22"),
    dim: wrap("2", "22"),
    green: wrap("32", "39"),
    yellow: wrap("33", "39"),
    red: wrap("31", "39"),
    cyan: wrap("36", "39"),
  };
}

function shouldUseColor() {
  if ("NO_COLOR" in process.env) return false;
  if (process.env.FORCE_COLOR && process.env.FORCE_COLOR !== "0") return true;
  return Boolean(process.stdout.isTTY);
}

function printHelp() {
  process.stdout.write(
    `mrm-validator v${PKG_VERSION} — Machine-Readable Marketing (MRM v${MRM_STANDARD_VERSION}) & GEO Validator
Standard: ${MRM_SPEC_URL}

Usage:
  mrm-validator <url> [options]

Options:
  --json               Output structured JSON report to stdout
  --min-score <0-100>  Fail with exit code 1 if score is below threshold (CI gate)
  --timeout <ms>       HTTP timeout per request in milliseconds (default: 15000)
  -h, --help           Show this help message
  -v, --version        Print package version

Examples:
  npx mrm-validator https://kurzemnek.ru
  npx mrm-validator https://example.com --min-score 85
  npx mrm-validator https://kurzemnek.ru --json
`
  );
}

function parseCliArgs(argv) {
  const opts = {
    url: null,
    json: false,
    minScore: null,
    timeout: 15000,
    help: false,
    version: false,
  };

  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "-h" || arg === "--help") {
      opts.help = true;
    } else if (arg === "-v" || arg === "--version") {
      opts.version = true;
    } else if (arg === "--json") {
      opts.json = true;
    } else if (arg === "--min-score" || arg.startsWith("--min-score=")) {
      const raw = arg.includes("=") ? arg.split("=")[1] : argv[++i];
      const val = Number(raw);
      if (!Number.isFinite(val) || val < 0 || val > 100) {
        throw new Error(`Invalid --min-score "${raw}". Expected a number between 0 and 100.`);
      }
      opts.minScore = val;
    } else if (arg === "--timeout" || arg.startsWith("--timeout=")) {
      const raw = arg.includes("=") ? arg.split("=")[1] : argv[++i];
      const val = Number(raw);
      if (!Number.isFinite(val) || val <= 0) {
        throw new Error(`Invalid --timeout "${raw}". Expected a positive integer in milliseconds.`);
      }
      opts.timeout = Math.floor(val);
    } else if (arg.startsWith("-")) {
      throw new Error(`Unknown option "${arg}". Run mrm-validator --help for usage.`);
    } else if (!opts.url) {
      opts.url = arg;
    } else {
      throw new Error(`Unexpected extra argument "${arg}".`);
    }
  }

  return opts;
}

function renderHumanReport(report, minScore) {
  const c = createColors(shouldUseColor());
  const lines = [];

  const gradeColor =
    report.score >= 85 ? c.green : report.score >= 60 ? c.yellow : c.red;

  lines.push("");
  lines.push(
    `${c.bold("MRM v2.0 & GEO Readiness Audit")} ${c.dim(`(mrm-validator v${PKG_VERSION})`)}`
  );
  lines.push(`${c.dim("Target:")}   ${c.cyan(report.targetUrl)}`);
  lines.push(`${c.dim("Standard:")} ${report.standardUrl}`);
  lines.push(
    `${c.dim("Score:")}    ${gradeColor(c.bold(`${report.score} / ${report.maxScore} (${report.grade})`))}` +
      ` ${c.dim(`in ${report.durationMs}ms`)}`
  );
  lines.push("");

  for (const chk of report.checks) {
    const icon =
      chk.status === "pass"
        ? c.green("[PASS]")
        : chk.status === "warn"
          ? c.yellow("[WARN]")
          : c.red("[FAIL]");
    const pts = `${String(chk.score).padStart(2, " ")}/${chk.maxScore}`;
    lines.push(`  ${icon} ${c.bold(pts)}  ${c.bold(chk.title)}`);
    lines.push(`               ${c.dim(chk.summary)}`);
  }

  const robotsCheck = report.checks.find((x) => x.id === "robots-txt");
  if (robotsCheck && robotsCheck.details && robotsCheck.details.bots) {
    const botBadges = Object.values(robotsCheck.details.bots).map((b) => {
      if (b.status === "explicit_allow") return c.green(`${b.bot}:explicit`);
      if (b.status === "wildcard_allow") return c.cyan(`${b.bot}:wildcard`);
      return c.red(`${b.bot}:BLOCKED`);
    });
    lines.push("");
    lines.push(`  ${c.bold("AI Bot Matrix:")} ${botBadges.join(c.dim(" · "))}`);
  }

  lines.push("");
  if (report.recommendations.length === 0) {
    lines.push(
      `  ${c.green("✓")} Full Machine-Readable Marketing (MRM v2.0) compliance verified.`
    );
  } else {
    lines.push(`  ${c.bold("Actionable Recommendations:")}`);
    for (let i = 0; i < report.recommendations.length; i += 1) {
      lines.push(`    ${i + 1}. ${report.recommendations[i]}`);
    }
  }

  if (minScore !== null) {
    lines.push("");
    if (report.score >= minScore) {
      lines.push(
        `  ${c.green("CI Gate:")} Score ${report.score} meets --min-score ${minScore}.`
      );
    } else {
      lines.push(
        `  ${c.red("CI Gate Failed:")} Score ${report.score} is below --min-score ${minScore}.`
      );
    }
  }

  lines.push("");
  return lines.join("\n");
}

async function main() {
  let opts;
  try {
    opts = parseCliArgs(process.argv.slice(2));
  } catch (err) {
    process.stderr.write(`Error: ${err instanceof Error ? err.message : String(err)}\n`);
    process.exitCode = 2;
    return;
  }

  if (opts.help) {
    printHelp();
    return;
  }

  if (opts.version) {
    process.stdout.write(`${PKG_VERSION}\n`);
    return;
  }

  if (!opts.url) {
    printHelp();
    process.exitCode = 2;
    return;
  }

  let report;
  try {
    report = await auditSite(opts.url, { timeout: opts.timeout });
  } catch (err) {
    process.stderr.write(`Error: ${err instanceof Error ? err.message : String(err)}\n`);
    process.exitCode = 2;
    return;
  }

  if (opts.json) {
    const payload =
      opts.minScore !== null
        ? { ...report, minScore: opts.minScore, passedGate: report.score >= opts.minScore }
        : report;
    process.stdout.write(`${JSON.stringify(payload, null, 2)}\n`);
  } else {
    process.stdout.write(renderHumanReport(report, opts.minScore));
  }

  if (opts.minScore !== null && report.score < opts.minScore) {
    process.exitCode = 1;
  }
}

main();
