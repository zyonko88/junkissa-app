/* =====================================================================
   吉本歯科医院｜広告データ書き出しスクリプト
   ---------------------------------------------------------------------
   ad.html から入稿用のファイル一式を dist/ に書き出します。

       npm i -D playwright && npx playwright install chromium
       node build.mjs

   出力（A＝白地／B＝テラコッタ地）
     yoshimoto-ad-100x47-{a,b}.pdf         仕上がり100×47mm・ベクター（入稿用）
     yoshimoto-ad-106x53-{a,b}-bleed.pdf   塗り足し3mm付き・ベクター（入稿用）
     yoshimoto-ad-100x47-{a,b}@350dpi.png  350dpi ラスター（Word・チラシ差し込み用）
     yoshimoto-ad-{a,b}-web.png            画面・メール用（横1200px）
   ===================================================================== */

import { chromium } from 'playwright';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const DIST = path.join(HERE, 'dist');
const PAGE_URL = pathToFileURL(path.join(HERE, 'ad.html')).href;

const MM = 96 / 25.4;             // 1mm あたりの CSS ピクセル
const PT = 72 / 25.4;             // 1mm あたりのポイント
const TRIM  = { w: 100, h: 47 };  // 仕上がり
const BLEED = { w: 106, h: 53 };  // 塗り足し3mm込み

fs.mkdirSync(DIST, { recursive: true });

/* ---------------------------------------------------------------------
   Chromium は PDF の用紙サイズを 1/75 インチ（約0.34mm）単位に丸めるため、
   100×47mm を指定しても実寸がわずかに大きい用紙になります。
   中身は用紙の左上を基準に描かれるので、MediaBox を正確な仕上がり寸法に
   置き換えれば、絵柄を一切ずらさずにピタリの用紙サイズにできます。
   バイト数を変えずに書き換えるので、相互参照表（xref）は壊れません。
   ------------------------------------------------------------------- */
function fitMediaBox(file, wMm, hMm) {
  const buf = fs.readFileSync(file);
  const src = buf.toString('latin1');
  const hits = [...src.matchAll(/MediaBox *\[([^\]]*)\]/g)];
  if (hits.length !== 1) {
    console.warn(`  ! ${path.basename(file)}: MediaBox が ${hits.length} 個。用紙サイズの補正を見送りました`);
    return;
  }
  const [, inner] = hits[0];
  const wPt = wMm * PT;
  const hPt = hMm * PT;

  // バイト数を増やせないので、収まるまで小数桁を落としていく
  const num = (v, p) => String(Number(v.toFixed(p)));
  let body = null;
  for (let p = 4; p >= 2 && body === null; p--) {
    const y1 = Number(Number(inner.trim().split(/\s+/)[3]).toFixed(p));
    const cand = `0 ${num(y1 - hPt, p)} ${num(wPt, p)} ${num(y1, p)}`;
    if (cand.length <= inner.length) body = cand;   // 絵柄は上端そろえ → 下の余白を削る
  }
  if (body === null) {
    console.warn(`  ! ${path.basename(file)}: 桁数が収まらず用紙サイズの補正を見送りました`);
    return;
  }
  const patched = src.replace(hits[0][0], `MediaBox [${body.padEnd(inner.length)}]`);
  fs.writeFileSync(file, Buffer.from(patched, 'latin1'));
}

const browser = await chromium.launch();

/** ad.html を指定の配色・用紙で開く */
async function open(variant, mode, deviceScaleFactor = 1) {
  const size = mode === 'bleed' ? BLEED : TRIM;
  const ctx = await browser.newContext({
    viewport: { width: Math.ceil(size.w * MM), height: Math.ceil(size.h * MM) },
    deviceScaleFactor,
  });
  const page = await ctx.newPage();
  await page.goto(PAGE_URL, { waitUntil: 'load' });
  await page.evaluate(
    ([v, m]) => { document.body.className = `variant-${v} mode-${m}`; },
    [variant, mode],
  );
  await page.evaluate(() => document.fonts.ready);
  return { page, ctx, size };
}

async function pdf(variant, mode, file) {
  const { page, ctx, size } = await open(variant, mode);
  const out = path.join(DIST, file);
  await page.pdf({
    path: out,
    width: `${size.w}mm`,
    height: `${size.h}mm`,
    margin: { top: 0, right: 0, bottom: 0, left: 0 },
    printBackground: true,
  });
  await ctx.close();
  fitMediaBox(out, size.w, size.h);
  console.log('✓', file);
}

/* 端に半端な１列が出ないよう、狙った画素数ちょうどに拡大して書き出す
   （縦横の倍率差は0.1%未満で、見た目には影響しません）            */
async function png(variant, file, { dpi, widthPx }) {
  const w = dpi ? Math.round(TRIM.w * dpi / 25.4) : widthPx;
  const h = Math.round(w * TRIM.h / TRIM.w);
  const ctx = await browser.newContext({ viewport: { width: w, height: h } });
  const page = await ctx.newPage();
  await page.goto(PAGE_URL, { waitUntil: 'load' });
  await page.evaluate(([v, w, h]) => {
    document.body.className = `variant-${v} mode-trim`;
    document.body.style.overflow = 'hidden';
    const s = document.querySelector('.sheet');
    s.style.transformOrigin = 'top left';
    s.style.transform = `scale(${w / s.offsetWidth}, ${h / s.offsetHeight})`;
  }, [variant, w, h]);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(DIST, file) });
  await ctx.close();
  console.log('✓', file, `(${w}×${h}px)`);
}

for (const v of ['a', 'b']) {
  await pdf(v, 'trim',  `yoshimoto-ad-100x47-${v}.pdf`);
  await pdf(v, 'bleed', `yoshimoto-ad-106x53-${v}-bleed.pdf`);
  await png(v, `yoshimoto-ad-100x47-${v}@350dpi.png`, { dpi: 350 });
  await png(v, `yoshimoto-ad-${v}-web.png`, { widthPx: 1200 });
}

await browser.close();
console.log('\ndist/ に書き出しました。');
