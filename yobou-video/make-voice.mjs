/* =========================================================================
   make-voice.mjs — ナレーションを合成して 1 本のトラックにする
   使い方: node make-voice.mjs

   1. LINES を Open JTalk で 1 行ずつ読み上げて wav にする
   2. 各行の実尺を測って vo.js に書き出す（scenes.js がこれを読む）
   3. VO_STARTS の時刻に並べて narration.wav を作る

   原稿を直したら、このスクリプトを流し直してから render.mjs を実行する。
   ========================================================================= */
import { spawnSync } from 'node:child_process';
import { mkdirSync, writeFileSync, readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.join(HERE, '.voice');
const DIC = process.env.OJT_DIC || '/var/lib/mecab/dic/open-jtalk/naist-jdic';
const VOICE = process.env.OJT_VOICE ||
  '/usr/share/hts-voice/nitech-jp-atr503-m001/nitech_jp_atr503_m001.htsvoice';
const FFMPEG = process.env.FFMPEG_PATH || 'ffmpeg';
const RATE = '0.92';   // 読み上げ速度（1.0 が標準。下げるとゆっくり）
const PITCH = '-2';    // 半音単位の高さ。下げると落ち着いた声になる

mkdirSync(WORK, { recursive: true });

/* --- 1. 1 行ずつ合成 --------------------------------------------------- */
const { LINES } = await import('./scenes.js');
const wavs = [];
LINES.forEach((line, i) => {
  const txt = path.join(WORK, `${String(i).padStart(2, '0')}.txt`);
  const wav = path.join(WORK, `${String(i).padStart(2, '0')}.wav`);
  // 鉤括弧は読み上げの間が不自然になるので外す
  writeFileSync(txt, line.replace(/[「」]/g, '') + '\n');
  const r = spawnSync('open_jtalk',
    ['-x', DIC, '-m', VOICE, '-r', RATE, '-fm', PITCH, '-ow', wav, txt]);
  if (r.status !== 0) {
    console.error(r.stderr?.toString() || '');
    throw new Error(`open_jtalk に失敗しました（行 ${i}）。`
      + ' apt-get install open-jtalk open-jtalk-mecab-naist-jdic'
      + ' hts-voice-nitech-jp-atr503-m001 を確認してください。');
  }
  wavs.push(wav);
});

/* --- 2. 実尺を測って vo.js を書き出す ---------------------------------- */
const durOf = (f) => {
  const b = readFileSync(f);
  // WAV ヘッダから data チャンクを探して秒数を出す
  const rate = b.readUInt32LE(24), bytesPerSec = b.readUInt32LE(28);
  let p = 12;
  while (p < b.length - 8) {
    const id = b.toString('ascii', p, p + 4), size = b.readUInt32LE(p + 4);
    if (id === 'data') return +(size / bytesPerSec).toFixed(3);
    p += 8 + size + (size % 2);
  }
  throw new Error('data チャンクが見つかりません: ' + f);
};

// 間合いは既存の vo.js から引き継ぐ（無ければ既定値）
let gaps = [];
if (existsSync(path.join(HERE, 'vo.js'))) {
  const prev = await import('./vo.js?t=' + Date.now());
  gaps = prev.VO.map((v) => v.gap);
}
const durs = wavs.map(durOf);

let out = '/* vo.js — ナレーション音声の実尺（秒）と、直前の行との間合い。\n'
  + '   make-voice.mjs が自動生成する。手で編集してよいのは gap だけ。 */\n\n'
  + 'export const VO = [\n';
durs.forEach((d, i) => {
  const g = i === 0 ? 0 : (gaps[i] ?? 0.8);
  out += `  { dur: ${d.toFixed(3).padStart(6)}, gap: ${g.toFixed(2)} },   // ${String(i).padStart(2)} ${LINES[i]}\n`;
});
out += '];\n';
writeFileSync(path.join(HERE, 'vo.js'), out);

/* --- 3. 時刻どおりに並べて 1 本にまとめる ------------------------------ */
const { VO_STARTS, DURATION } = await import('./scenes.js?t=' + Date.now());

const args = ['-y'];
wavs.forEach((w) => args.push('-i', w));
// 各行を開始時刻までずらし、前後に短いフェードを付けて重ねる
const parts = wavs.map((_, i) =>
  `[${i}:a]afade=t=in:st=0:d=0.05,`
  + `afade=t=out:st=${(durs[i] - 0.08).toFixed(3)}:d=0.08,`
  + `adelay=${Math.round(VO_STARTS[i] * 1000)}|${Math.round(VO_STARTS[i] * 1000)}[a${i}]`
).join(';');
const mixIn = wavs.map((_, i) => `[a${i}]`).join('');
args.push('-filter_complex',
  `${parts};${mixIn}amix=inputs=${wavs.length}:normalize=0:dropout_transition=0,`
  + `apad,atrim=0:${DURATION},aresample=48000,alimiter=level_in=1:level_out=0.9[out]`);
args.push('-map', '[out]', '-ac', '2', '-c:a', 'pcm_s16le',
  path.join(HERE, 'narration.wav'));

const m = spawnSync(FFMPEG, args, { stdio: ['ignore', 'ignore', 'pipe'] });
if (m.status !== 0) { console.error(m.stderr.toString().slice(-2500)); process.exit(1); }

console.log(`ナレーション ${wavs.length} 行を合成しました。`);
console.log(`最後の行の終わり ${(VO_STARTS[wavs.length - 1] + durs[durs.length - 1]).toFixed(2)}s`
  + ` / 全長 ${DURATION}s`);
console.log('-> ' + path.join(HERE, 'narration.wav'));
