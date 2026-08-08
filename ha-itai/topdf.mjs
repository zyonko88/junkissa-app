// 全ページを印刷レビュー用のPDFに書き出す。
//
//   cd ha-itai
//   npm install pdf-lib
//   node topdf.mjs
//
// print/ に、ページごとのPDFと、前後半2冊にまとめたPDFを出力します。
// Chrome DevTools Protocol の Page.printToPDF を使うため、背景色ごと印刷されます。
// CHROME にお使いの Chrome / Chromium の実行ファイルのパスを指定してください。
import { readFileSync, writeFileSync, unlinkSync, mkdirSync, readdirSync, statSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { PDFDocument } from 'pdf-lib';

const SITE = dirname(fileURLToPath(import.meta.url));
const OUT = join(SITE, 'print');
const CHROME = process.env.CHROME_PATH
  || '/opt/pw-browsers/chromium-1194/chrome-linux/chrome';
const PORT = Number(process.env.CDP_PORT || 9333);

// 出力順（トップ → 症状別。サイトのカードの並び順に合わせています）
const ORDER = ['index', 'hurts_a_lot', 'die', 'medicine', 'spot', 'come_and_go', 'bite',
  'bruxism', 'stain', 'sweet', 'brush', 'after', 'other', 'all', 'not', 'lymph', 'sinusitis'];

// 前半・後半の分割位置（1ファイルが送信上限を超えないように分けています）
const SPLIT = 9;

const PRINT_CSS = `
@media print {
  /* レビュー用なので、ヘッダー・ナビ・フッター・バナーも印刷する */
  .site-header, .gnav, .site-footer, .banner { display: block !important; }
  .site-header { position: static !important; background: #fff !important; }
  .site-header__inner { display: flex !important; }
  .sticky-cta { display: none !important; }
  .site-footer { padding-bottom: 40px !important; }
  * { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
  /* 途中で割れると読みにくい塊は、できるだけ次ページへ送る */
  .symptom-card, .dos, .callout, .faq__item, .checklist, .summary, .consult,
  .doctor, .trust-card, .pillar, .flow li, .toc, .lead-box, .related a,
  table.tbl, .info-table, .hours-table { break-inside: avoid; page-break-inside: avoid; }
  .article h2, .article h3, .section__head { break-after: avoid; page-break-after: avoid; }
  .table-scroll { overflow: visible !important; }
}
`;

mkdirSync(OUT, { recursive: true });
writeFileSync(join(SITE, '_pdf_print.css'), PRINT_CSS);

const temps = [];
for (const slug of ORDER) {
  const src = slug === 'index' ? 'index.html' : `${slug}.html`;
  const html = readFileSync(join(SITE, src), 'utf8')
    .replace('</head>', '  <link rel="stylesheet" href="_pdf_print.css" media="print">\n</head>');
  const tmp = `_pdf_${slug}.html`;
  writeFileSync(join(SITE, tmp), html);
  temps.push({ slug, tmp });
}

const chrome = spawn(CHROME, [
  '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
  `--remote-debugging-port=${PORT}`, '--remote-allow-origins=*', 'about:blank',
], { stdio: 'ignore' });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function browserWs() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/version`);
      return (await r.json()).webSocketDebuggerUrl;
    } catch { await sleep(250); }
  }
  throw new Error('Chrome が起動しませんでした。CHROME_PATH を確認してください。');
}

const ws = new WebSocket(await browserWs());
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

let nextId = 1;
const pending = new Map();
const events = [];
ws.onmessage = (m) => {
  const msg = JSON.parse(m.data);
  if (msg.id && pending.has(msg.id)) {
    const { res, rej } = pending.get(msg.id);
    pending.delete(msg.id);
    msg.error ? rej(new Error(JSON.stringify(msg.error))) : res(msg.result);
  } else if (msg.method) {
    events.push(msg);
  }
};
const send = (method, params = {}, sessionId) =>
  new Promise((res, rej) => {
    const id = nextId++;
    pending.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
  });

async function waitLoad(sessionId, ms = 15000) {
  const until = Date.now() + ms;
  while (Date.now() < until) {
    const i = events.findIndex((e) => e.method === 'Page.loadEventFired' && e.sessionId === sessionId);
    if (i >= 0) { events.splice(i, 1); return true; }
    await sleep(80);
  }
  return false;
}

const files = [];
for (const { slug, tmp } of temps) {
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  await send('Page.enable', {}, sessionId);
  await send('Page.navigate', { url: `file://${join(SITE, tmp)}` }, sessionId);
  await waitLoad(sessionId);
  await sleep(700); // フォントとSVGの描画待ち

  const { data } = await send('Page.printToPDF', {
    printBackground: true,
    paperWidth: 8.27, paperHeight: 11.69,           // A4 縦
    marginTop: 0.35, marginBottom: 0.45, marginLeft: 0.3, marginRight: 0.3,
    // 等倍だとレイアウト幅がスマホ用の分岐（720px以下）に入ってしまうため縮小する。
    // 0.8 でレイアウト幅 ≒ 910px となり、PC表示のまま印刷できる。
    scale: 0.8,
    displayHeaderFooter: true,
    headerTemplate: '<div></div>',
    footerTemplate:
      `<div style="width:100%;font-size:7px;color:#888;padding:0 12mm;`
      + `font-family:sans-serif;display:flex;justify-content:space-between;">`
      + `<span>${slug === 'index' ? 'index.html' : `${slug}.html`}</span>`
      + `<span class="pageNumber"></span>/<span class="totalPages"></span></div>`,
  }, sessionId);

  const file = join(OUT, `${String(files.length + 1).padStart(2, '0')}_${slug}.pdf`);
  writeFileSync(file, Buffer.from(data, 'base64'));
  files.push(file);
  await send('Target.closeTarget', { targetId });
  console.log('  ', file.split('/').pop());
}

ws.close();
chrome.kill();

// 前後半の2冊にまとめる
const volumes = [
  { name: 'ha-itai_1_トップ〜しみる.pdf', title: '歯が痛い専門サイト（吉本歯科医院）前半', src: files.slice(0, SPLIT) },
  { name: 'ha-itai_2_甘い物〜副鼻腔炎.pdf', title: '歯が痛い専門サイト（吉本歯科医院）後半', src: files.slice(SPLIT) },
];
for (const v of volumes) {
  const merged = await PDFDocument.create();
  merged.setTitle(v.title);
  for (const f of v.src) {
    const doc = await PDFDocument.load(readFileSync(f));
    (await merged.copyPages(doc, doc.getPageIndices())).forEach((p) => merged.addPage(p));
  }
  const out = join(OUT, v.name);
  writeFileSync(out, await merged.save());
  console.log(`\n${v.name}  ${merged.getPageCount()}ページ  ${(statSync(out).size / 1048576).toFixed(1)}MB`);
}

for (const { tmp } of temps) unlinkSync(join(SITE, tmp));
unlinkSync(join(SITE, '_pdf_print.css'));
console.log(`\n出力先: ${OUT}（${readdirSync(OUT).length} ファイル）`);
