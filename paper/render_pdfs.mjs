import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const reqBase = process.env.PLAYWRIGHT_PACKAGE_JSON || path.join(__dirname, "..", "package.json");
const require = createRequire(reqBase);
const { chromium } = require("playwright-core");

const launchOpts = { headless: true };
if (process.env.CHROMIUM_PATH) {
  launchOpts.executablePath = process.env.CHROMIUM_PATH;
}
const browser = await chromium.launch(launchOpts);

try {
  for (const [htmlFile, pdfFile] of [
    ["paper_en.html", "MRM_WebBench_Preprint_EN_v1.pdf"],
    ["paper_ru.html", "MRM_WebBench_Paper_RU_v1.pdf"],
  ]) {
    const page = await browser.newPage();
    const htmlPath = path.join(__dirname, htmlFile);
    const pdfPath = path.join(__dirname, pdfFile);
    await page.goto(`file://${htmlPath}`, { waitUntil: "networkidle" });
    await page.pdf({
      path: pdfPath,
      format: "A4",
      printBackground: true,
      displayHeaderFooter: true,
      headerTemplate: `<div></div>`,
      footerTemplate: `<div style="width:100%; font-family: Inter, sans-serif; font-size: 7.5pt; color: #64748b; padding: 0 15mm; display:flex; justify-content:space-between;">
        <span>Kurzemnek (2026) · Machine-Readable Marketing Working Paper MRM-WP-2026-02-v1.0 (kurzemnek.ru/method)</span>
        <span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span>
      </div>`,
      margin: { top: "14mm", right: "15mm", bottom: "16mm", left: "15mm" },
    });
    await page.close();
    console.log(`Rendered ${pdfFile}`);
  }
} finally {
  await browser.close();
}
