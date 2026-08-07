// index.html から A4 の PDF を生成する（任意・Playwright が必要）。
// 使い方: node build-pdf.mjs
// ※ 通常は index.html をブラウザで開き「印刷 / PDFで保存」ボタンでも同じものが作れます。
import { chromium } from 'playwright';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const dir = dirname(fileURLToPath(import.meta.url));
const out = join(dir, '吉本歯科医院_受付会計マニュアル.pdf');

const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto(pathToFileURL(join(dir, 'index.html')).href, { waitUntil: 'load' });
await page.waitForFunction(() => document.querySelectorAll('#doc h2').length > 0);

const style = 'font-size:8px; color:#666; width:100%; padding:0 12mm;';
await page.pdf({
  path: out,
  format: 'A4',
  printBackground: true,
  margin: { top: '16mm', bottom: '16mm', left: '12mm', right: '12mm' },
  displayHeaderFooter: true,
  headerTemplate: `<div style="${style} text-align:right;">吉本歯科医院　受付・会計業務マニュアル</div>`,
  footerTemplate: `<div style="${style} text-align:center;"><span class="pageNumber"></span> / <span class="totalPages"></span></div>`,
});
await browser.close();
console.log('生成しました:', out);
