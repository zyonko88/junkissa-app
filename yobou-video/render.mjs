/* =========================================================================
   render.mjs — index.html を 1 コマずつ描画して MP4 に書き出す
   使い方: node render.mjs [出力パス] [fps]
   ========================================================================= */
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import path from 'node:path';

const HERE = path.dirname(fileURLToPath(import.meta.url));

// ES モジュールは file:// から読めないので簡易 HTTP サーバーで配信する
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = createServer(async (req, res) => {
  const rel = decodeURIComponent(req.url.split('?')[0]);
  const file = path.join(HERE, rel === '/' ? 'index.html' : rel);
  try {
    const body = await readFile(file);
    res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
    res.end(body);
  } catch {
    res.writeHead(404); res.end('not found');
  }
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}/`;
const OUT = process.argv[2] || path.join(HERE, 'yobou-yoshimoto.mp4');
const FPS = Number(process.argv[3] || 30);
const W = 1920, H = 1080;
const CHROME = process.env.CHROME_PATH || '/opt/pw-browsers/chromium-1194/chrome-linux/chrome';
const FFMPEG = process.env.FFMPEG_PATH || 'ffmpeg';

const browser = await chromium.launch({
  executablePath: CHROME,
  args: ['--force-device-scale-factor=1', '--hide-scrollbars', '--disable-lcd-text'],
});
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
await page.goto(BASE);
await page.waitForFunction('window.__ready === true');

const duration = await page.evaluate(() => window.DURATION);
const total = Math.round(duration * FPS);
console.log(`書き出し: ${duration}s / ${FPS}fps / ${total} コマ -> ${OUT}`);

const ff = spawn(FFMPEG, [
  '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
  '-preset', 'medium', '-movflags', '+faststart',
  OUT,
], { stdio: ['pipe', 'inherit', 'inherit'] });

const write = (buf) =>
  new Promise((res, rej) => {
    if (ff.stdin.write(buf)) return res();
    ff.stdin.once('drain', res);
    ff.stdin.once('error', rej);
  });

const t0 = Date.now();
for (let i = 0; i < total; i++) {
  await page.evaluate((t) => window.render(t), i / FPS);
  const buf = await page.screenshot({ type: 'png' });
  await write(buf);
  if (i % 150 === 0 || i === total - 1) {
    const pct = ((i + 1) / total) * 100;
    const el = (Date.now() - t0) / 1000;
    console.log(`  ${pct.toFixed(1)}%  (${i + 1}/${total})  経過 ${el.toFixed(0)}s`);
  }
}
ff.stdin.end();
await new Promise((r) => ff.on('close', r));
await browser.close();
server.close();
console.log('完了:', OUT);
