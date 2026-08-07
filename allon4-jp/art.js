/* =========================================================================
   art.js — ホワイトボードアニメ用 SVG 線画ライブラリ
   すべて「ストローク（線）の配列」として定義する。
   エンジン側が stroke-dashoffset を動かすことで「手描きされていく」表現になる。

   各アイテムは { w, h, strokes:[ {d, fill?, sw?, cap?} ] } を返す。
   ローカル座標は左上原点、w×h の箱に収める。
   ========================================================================= */

const SW = 2.4; // 標準線幅

/* ---------- 汎用ヘルパ ---------- */
const S = (d, o = {}) => ({ d, sw: o.sw ?? SW, fill: o.fill ?? null, cap: o.cap ?? 'round' });
const F = (d, o = {}) => S(d, { ...o, fill: o.fill ?? '#151515' }); // 塗りつぶし
const ellipse = (cx, cy, rx, ry) =>
  `M${cx - rx},${cy} a${rx},${ry} 0 1 0 ${rx * 2},0 a${rx},${ry} 0 1 0 ${-rx * 2},0`;
const circle = (cx, cy, r) => ellipse(cx, cy, r, r);
const rect = (x, y, w, h) => `M${x},${y} h${w} v${h} h${-w} Z`;

/* =========================================================================
   人物
   ローカル箱は 100 × 172（足元 y=168）。
   opts = { hair, expr, outfit, arms, tone }
   ========================================================================= */

const HAIR = {
  // 女性・ボブ（ゆき子）
  bobF: [
    F(
      'M31,50 L31,26 C31,10 40,3 50,3 C60,3 69,10 69,26 L69,50 L62,50 L62,25 ' +
        'C62,17 57,14 50,14 C43,14 38,17 38,25 L38,50 Z'
    ),
  ],
  // 女性・外ハネショート（みどり）
  wavyF: [
    F(
      'M30,44 C24,50 26,57 33,52 L33,25 C33,10 41,3 50,3 C59,3 67,10 67,25 L67,52 ' +
        'C74,57 76,50 70,44 L62,44 L62,24 C62,16 57,13 50,13 C43,13 38,16 38,24 L38,44 Z'
    ),
  ],
  // 男性・短髪（健太）
  shortM: [
    F(
      'M32,29 C32,12 40,5 50,5 C60,5 68,12 68,29 C67,23 64,17 57,18 ' +
        'C51,19 45,23 40,22 C36,21 33,24 32,29 Z'
    ),
  ],
  // 先生（白髪まじり・輪郭のみ）
  docM: [
    S('M32,29 C32,12 40,5 50,5 C60,5 68,12 68,29'),
    S('M34,24 C40,19 46,21 51,18'),
    S('M53,18 C58,19 63,22 66,26'),
    S('M36,15 C42,11 48,12 53,10'),
  ],
};

const BROW = {
  neutral: [S('M40,20 L47,20', { sw: 2 }), S('M53,20 L60,20', { sw: 2 })],
  sad: [S('M40,22 L47,18', { sw: 2 }), S('M53,18 L60,22', { sw: 2 })],
  worry: [S('M40,21 L47,18', { sw: 2 }), S('M53,18 L60,21', { sw: 2 })],
  happy: [S('M40,19 Q43.5,16 47,19', { sw: 2 }), S('M53,19 Q56.5,16 60,19', { sw: 2 })],
};

const MOUTH = {
  neutral: [S('M44,38 L56,38', { sw: 2.2 })],
  smile: [S('M42,35 Q50,43 58,35', { sw: 2.2 })],
  bigsmile: [
    F('M41,35 Q50,47 59,35 Z'),
    S('M41,35 L59,35', { sw: 2 }),
  ],
  sad: [S('M43,40 Q50,35 57,40', { sw: 2.2 })],
  pain: [F(ellipse(50, 38, 4.5, 5.5))],
};

const EYES = {
  open: [F(ellipse(43.5, 28, 2, 2.6)), F(ellipse(56.5, 28, 2, 2.6))],
  closed: [S('M40,28 Q43.5,24.5 47,28', { sw: 2 }), S('M53,28 Q56.5,24.5 60,28', { sw: 2 })],
  squint: [S('M40,29 L47,27', { sw: 2 }), S('M53,27 L60,29', { sw: 2 })],
};

const EXPR = {
  neutral: { brow: 'neutral', eyes: 'open', mouth: 'neutral' },
  smile: { brow: 'happy', eyes: 'closed', mouth: 'smile' },
  bigsmile: { brow: 'happy', eyes: 'closed', mouth: 'bigsmile' },
  sad: { brow: 'sad', eyes: 'open', mouth: 'sad' },
  worry: { brow: 'worry', eyes: 'open', mouth: 'sad' },
  pain: { brow: 'worry', eyes: 'squint', mouth: 'pain' },
};

const OUTFIT = {
  // カーディガン＋スカート（ゆき子）
  cardigan: () => [
    S('M36,56 Q50,49 64,56 L67,97 L33,97 Z'),
    S('M44,52 L50,62 L56,52', { sw: 2 }),
    S('M50,62 L50,97', { sw: 1.8 }),
    S('M33,97 L29,126 L71,126 L67,97'),
    S('M38,126 L36,157 L44,157 L45,126'),
    S('M55,126 L56,157 L64,157 L62,126'),
    S('M36,157 Q31,158 31,163 L45,163 L44,157'),
    S('M64,157 L56,157 L55,163 L69,163 Q69,158 64,157'),
  ],
  // ブラウス＋パンツ（みどり）
  blouse: () => [
    S('M36,56 Q50,49 64,56 L66,95 L34,95 Z'),
    S('M44,52 L50,61 L56,52', { sw: 2 }),
    S('M34,95 L36,157 L47,157 L50,108 L53,157 L64,157 L66,95'),
    S('M36,157 Q31,158 31,163 L47,163 L47,157'),
    S('M64,157 L53,157 L53,163 L69,163 Q69,158 64,157'),
  ],
  // シャツ＋スラックス（健太）
  shirt: () => [
    S('M34,56 Q50,48 66,56 L68,98 L32,98 Z'),
    S('M43,51 L50,63 L57,51', { sw: 2 }),
    S('M32,98 L34,157 L47,157 L50,110 L53,157 L66,157 L68,98'),
    S('M34,157 Q29,158 29,163 L47,163 L47,157'),
    S('M66,157 L53,157 L53,163 L71,163 Q71,158 66,157'),
  ],
  // 白衣（先生）
  coat: () => [
    S('M34,56 Q50,48 66,56 L70,120 L30,120 Z'),
    S('M43,51 L50,66 L57,51', { sw: 2 }),
    S('M50,66 L50,120', { sw: 1.8 }),
    S(rect(57, 92, 9, 10), { sw: 1.8 }),
    S('M38,120 L37,157 L46,157 L46,120'),
    S('M54,120 L54,157 L63,157 L62,120'),
    S('M37,157 Q32,158 32,163 L46,163 L46,157'),
    S('M63,157 L54,157 L54,163 L68,163 Q68,158 63,157'),
  ],
};

const ARMS = {
  // 両腕を下ろす
  down: () => [
    S('M36,57 L25,89 L32,91 L41,59'),
    S('M64,57 L75,89 L68,91 L59,59'),
    S(circle(27.5, 94, 4.2)),
    S(circle(72.5, 94, 4.2)),
  ],
  // 両手を口元に（痛み）
  cheek: () => [
    S('M37,58 L30,48 L36,42 L43,50'),
    S('M63,58 L70,48 L64,42 L57,50'),
    S(circle(31, 40, 5)),
    S(circle(69, 40, 5)),
  ],
  // 片手を上げる（説明・挨拶）
  wave: () => [
    S('M37,58 L28,90 L34,92 L42,60'),
    S(circle(30.5, 94, 4)),
    S('M63,58 L80,38 L74,33 L58,55'),
    S(circle(79, 29, 5)),
  ],
  // 腕組み
  fold: () => [
    S('M36,60 L34,74 Q50,80 66,74 L64,60'),
    S('M34,74 Q50,68 66,74', { sw: 1.8 }),
    S('M64,72 L70,88 L64,90 L59,76'),
  ],
  // 胸に手を当てる（安心・喜び）
  hold: () => [
    S('M37,58 L30,78 L44,84 L47,76'),
    S(circle(45, 80, 4.5)),
    S('M63,58 L72,90 L66,92 L58,60'),
    S(circle(69.5, 94, 4)),
  ],
};

/** 人物 */
function person(opts = {}) {
  const {
    hair = 'bobF',
    expr = 'neutral',
    outfit = 'cardigan',
    arms = 'down',
    glasses = false,
  } = opts;
  const e = EXPR[expr] || EXPR.neutral;
  const out = [];
  // 体 → 頭 の順で描く（ホワイトボード風に下から積み上げる感じ）
  out.push(...OUTFIT[outfit]());
  out.push(...ARMS[arms]());
  out.push(S('M45,44 L45,53'), S('M55,44 L55,53')); // 首
  out.push(S(ellipse(50, 28, 18, 20))); // 顔の輪郭
  out.push(...HAIR[hair]);
  out.push(...BROW[e.brow]);
  out.push(...EYES[e.eyes]);
  out.push(...MOUTH[e.mouth]);
  if (glasses) {
    out.push(
      S(rect(37, 24, 11, 8), { sw: 1.8 }),
      S(rect(52, 24, 11, 8), { sw: 1.8 }),
      S('M48,28 L52,28', { sw: 1.8 }),
      S('M37,27 L32,26', { sw: 1.8 }),
      S('M63,27 L68,26', { sw: 1.8 })
    );
  }
  return { w: 100, h: 172, strokes: out };
}

/* ---- キャラクター プリセット（日本人設定） ---- */
export const YUKIKO = (expr = 'neutral', arms = 'down') =>
  person({ hair: 'bobF', outfit: 'cardigan', expr, arms });
export const KENTA = (expr = 'neutral', arms = 'down') =>
  person({ hair: 'shortM', outfit: 'shirt', expr, arms });
export const MIDORI = (expr = 'smile', arms = 'down') =>
  person({ hair: 'wavyF', outfit: 'blouse', expr, arms });
export const SENSEI = (expr = 'smile', arms = 'wave') =>
  person({ hair: 'docM', outfit: 'coat', expr, arms, glasses: true });

/* =========================================================================
   口元・歯
   ========================================================================= */

/* --- 口元アップ（正面の笑顔） ---
   唇＝木の葉型。上の歯を大きく、下の歯を小さく並べる。      */
function mouthBase(kind) {
  const X0 = 24, X1 = 166, N = 10;
  const UP_TOP = (x) => 30 + Math.pow((x - 95) / 71, 2) * 16; // 上の歯ぐきライン
  const UP_BOT = (x) => 70 - Math.pow((x - 95) / 71, 2) * 12; // 上の歯の切縁
  const LO_TOP = (x) => 76 - Math.pow((x - 95) / 71, 2) * 8;
  const LO_BOT = (x) => 92 - Math.pow((x - 95) / 71, 2) * 12;
  const curve = (f, x0 = X0, x1 = X1) => {
    const pts = [];
    for (let i = 0; i <= 16; i++) {
      const x = x0 + ((x1 - x0) * i) / 16;
      pts.push(`${x.toFixed(1)},${f(x).toFixed(1)}`);
    }
    return 'M' + pts.join(' L');
  };

  const st = [
    // 唇（横に広い笑顔）
    S('M6,44 C46,2 144,2 184,44 C152,104 38,108 6,44 Z'),
    S('M14,44 C50,16 140,16 176,44', { sw: 1.6 }), // 上唇の厚み
  ];
  st.push(S(curve(UP_TOP), { sw: 2 }));
  st.push(S(curve(UP_BOT), { sw: 2.4 }));

  const missing = kind === 'bad' ? new Set([3, 7]) : new Set();
  const decayed = kind === 'bad' ? new Set([1, 5, 9]) : new Set();

  for (let i = 1; i < N; i++) {
    const x = X0 + ((X1 - X0) * i) / N;
    st.push(S(`M${x.toFixed(1)},${UP_TOP(x).toFixed(1)} L${x.toFixed(1)},${UP_BOT(x).toFixed(1)}`, { sw: 1.5 }));
  }
  // 抜けている歯＝黒く抜ける
  for (const i of missing) {
    const xa = X0 + ((X1 - X0) * i) / N;
    const xb = X0 + ((X1 - X0) * (i + 1)) / N;
    st.push(
      F(
        `M${xa.toFixed(1)},${UP_TOP(xa).toFixed(1)} L${xb.toFixed(1)},${UP_TOP(xb).toFixed(1)} ` +
          `L${xb.toFixed(1)},${UP_BOT(xb).toFixed(1)} L${xa.toFixed(1)},${UP_BOT(xa).toFixed(1)} Z`
      )
    );
  }
  // 虫歯＝黒い点
  for (const i of decayed) {
    const xc = X0 + ((X1 - X0) * (i + 0.5)) / N;
    st.push(F(circle(xc, (UP_TOP(xc) + UP_BOT(xc)) / 2 + 3, 3.2)));
  }

  // 下の歯
  st.push(S(curve(LO_TOP, X0 + 16, X1 - 16), { sw: 2 }));
  st.push(S(curve(LO_BOT, X0 + 16, X1 - 16), { sw: 2 }));
  for (let i = 1; i < 7; i++) {
    const x = X0 + 16 + ((X1 - X0 - 32) * i) / 7;
    st.push(S(`M${x.toFixed(1)},${LO_TOP(x).toFixed(1)} L${x.toFixed(1)},${LO_BOT(x).toFixed(1)}`, { sw: 1.3 }));
  }
  return { w: 190, h: 112, strokes: st };
}

/** 健康な歯の笑顔 */
export const mouthHealthy = () => mouthBase('good');
/** 虫歯・欠損のある歯 */
export const mouthBad = () => mouthBase('bad');

/* =========================================================================
   下顎骨とインプラント
   variant: 'bone'（骨のみ） | 'implants'（4本埋入） | 'temp'（仮歯） | 'final'（本歯）
   ========================================================================= */
export const jaw = (variant = 'implants') => {
  // 歯列弓（U字）を楕円で定義。CX,CY を中心に、外向きが「骨の奥」。
  const CX = 90, CY = 14;
  const A0 = 0.055 * Math.PI, A1 = 0.945 * Math.PI; // 描く角度の範囲
  const at = (a, rx, ry) => [CX - Math.cos(a) * rx, CY + Math.sin(a) * ry];
  const arc = (rx, ry) => {
    const pts = [];
    for (let i = 0; i <= 28; i++) {
      const a = A0 + ((A1 - A0) * i) / 28;
      const [x, y] = at(a, rx, ry);
      pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
    }
    return 'M' + pts.join(' L');
  };

  const RIDGE = [62, 68]; // 歯槽頂（歯が乗るライン）
  const OUTER = [80, 92]; // 骨の外縁

  const st = [
    S(arc(...OUTER)),
    S(arc(...RIDGE)),
    // 左右の端を閉じる
    S(`M${at(A0, ...OUTER).map((v) => v.toFixed(1))} L${at(A0, ...RIDGE).map((v) => v.toFixed(1))}`, { sw: 2 }),
    S(`M${at(A1, ...OUTER).map((v) => v.toFixed(1))} L${at(A1, ...RIDGE).map((v) => v.toFixed(1))}`, { sw: 2 }),
  ];

  /** 歯槽頂から骨の奥へ向かってインプラントを立てる */
  const screw = (a, extraTilt = 0) => {
    const [sx, sy] = at(a, ...RIDGE);
    // 外向き（骨の中へ向かう）単位ベクトル。P(a)=(CX-rx·cos a, CY+ry·sin a) の半径方向。
    let dx = -Math.cos(a) * RIDGE[0], dy = Math.sin(a) * RIDGE[1];
    const n = Math.hypot(dx, dy); dx /= n; dy /= n;
    if (extraTilt) {
      const r = (Math.PI / 180) * extraTilt;
      [dx, dy] = [dx * Math.cos(r) - dy * Math.sin(r), dx * Math.sin(r) + dy * Math.cos(r)];
    }
    const px = -dy, py = dx;
    const L = 17, W = 5; // 骨の厚み（RIDGE→OUTER）に収まる長さ
    const p = (t, s) => `${(sx + dx * t + px * s).toFixed(1)},${(sy + dy * t + py * s).toFixed(1)}`;
    const g = [S(`M${p(0, -W)} L${p(L - 4, -W)} L${p(L, 0)} L${p(L - 4, W)} L${p(0, W)} Z`, { sw: 2 })];
    for (let i = 1; i <= 3; i++) {
      const t = 2.5 + (i / 4) * (L - 6);
      g.push(S(`M${p(t, -W)} L${p(t + 2.8, W)}`, { sw: 1.3 }));
    }
    return g;
  };

  if (variant !== 'bone') {
    // 前方2本＝ほぼ垂直、後方2本＝斜めに埋入（All-on-4 の特徴）
    st.push(...screw(0.40 * Math.PI));
    st.push(...screw(0.60 * Math.PI));
    st.push(...screw(0.16 * Math.PI, -14));
    st.push(...screw(0.84 * Math.PI, 14));
  }

  if (variant === 'temp') {
    // 仮歯＝一体型のブリッジ
    st.push(S(arc(RIDGE[0] - 6, RIDGE[1] - 7), { sw: 2.6 }));
    st.push(S(arc(RIDGE[0] - 18, RIDGE[1] - 20), { sw: 2.6 }));
    const e0 = at(A0, RIDGE[0] - 6, RIDGE[1] - 7), e1 = at(A0, RIDGE[0] - 18, RIDGE[1] - 20);
    const f0 = at(A1, RIDGE[0] - 6, RIDGE[1] - 7), f1 = at(A1, RIDGE[0] - 18, RIDGE[1] - 20);
    st.push(S(`M${e0[0].toFixed(1)},${e0[1].toFixed(1)} L${e1[0].toFixed(1)},${e1[1].toFixed(1)}`, { sw: 2.2 }));
    st.push(S(`M${f0[0].toFixed(1)},${f0[1].toFixed(1)} L${f1[0].toFixed(1)},${f1[1].toFixed(1)}`, { sw: 2.2 }));
  }

  if (variant === 'final' || variant === 'implants') {
    // 人工歯（1本ずつ）を歯列弓に沿って並べる
    const n = 11;
    for (let i = 0; i < n; i++) {
      const a = A0 + 0.03 + ((A1 - A0 - 0.06) * (i + 0.5)) / n;
      const [cx, cy] = at(a, RIDGE[0] - 5, RIDGE[1] - 6);
      // 歯は外向き法線に沿って立てる
      const deg =
        (Math.atan2(Math.sin(a) * RIDGE[1], -Math.cos(a) * RIDGE[0]) * 180) / Math.PI - 90;
      const w = 9, h = 13;
      const r = (Math.PI / 180) * deg;
      const c = Math.cos(r), s = Math.sin(r);
      const pt = (u, v) =>
        `${(cx + u * c - v * s).toFixed(1)},${(cy + u * s + v * c).toFixed(1)}`;
      st.push(S(`M${pt(-w / 2, -h / 2)} L${pt(w / 2, -h / 2)} L${pt(w / 2, h / 2)} L${pt(-w / 2, h / 2)} Z`, { sw: 1.5 }));
    }
  }
  return { w: 180, h: 112, strokes: st };
};

/* =========================================================================
   小道具
   ========================================================================= */

/** 稲妻（痛み） */
export const bolt = () => ({
  w: 26, h: 44,
  strokes: [F('M14,0 L2,24 L10,24 L4,44 L24,16 L14,16 L22,0 Z')],
});

/** 食事のお皿 */
export const plate = () => ({
  w: 120, h: 84,
  strokes: [
    S(ellipse(60, 42, 56, 34)),
    S(ellipse(60, 42, 44, 26), { sw: 1.8 }),
    S('M34,44 C40,28 56,24 64,32 C72,40 66,54 52,54 C42,54 36,50 34,44'), // 具材
    S('M74,32 L92,30', { sw: 2 }),
    S('M74,38 L92,36', { sw: 2 }),
    S('M74,44 L90,43', { sw: 2 }),
  ],
});

/** りんご */
export const apple = () => ({
  w: 44, h: 48,
  strokes: [
    F('M22,12 C14,4 2,10 4,24 C6,40 16,46 22,46 C28,46 38,40 40,24 C42,10 30,4 22,12 Z'),
    S('M22,12 L23,2', { sw: 2.2 }),
    S('M23,4 C30,0 34,4 30,8 C27,11 24,9 23,6', { sw: 2 }),
  ],
});

/** 家（こもりがち） */
export const house = () => ({
  w: 110, h: 96,
  strokes: [
    S('M6,44 L55,6 L104,44'),
    S('M16,42 L16,90 L94,90 L94,42'),
    S(rect(44, 58, 22, 32)),
    S(rect(24, 54, 14, 14), { sw: 1.8 }),
    S(rect(72, 54, 14, 14), { sw: 1.8 }),
    S('M31,54 L31,68', { sw: 1.4 }),
    S('M24,61 L38,61', { sw: 1.4 }),
    S('M79,54 L79,68', { sw: 1.4 }),
    S('M72,61 L86,61', { sw: 1.4 }),
    F(circle(61, 74, 2)),
  ],
});

/** 吹き出し（楕円）＋しっぽ。tail: 'bl'|'br' */
export const bubble = (w = 200, h = 120, tail = 'bl') => {
  const cx = w / 2, cy = h / 2 - 6, rx = w / 2 - 4, ry = h / 2 - 14;
  const t =
    tail === 'bl'
      ? `M${cx - rx * 0.5},${cy + ry * 0.82} L${cx - rx * 0.72},${h - 2} L${cx - rx * 0.18},${cy + ry * 0.96}`
      : `M${cx + rx * 0.5},${cy + ry * 0.82} L${cx + rx * 0.72},${h - 2} L${cx + rx * 0.18},${cy + ry * 0.96}`;
  return { w, h, strokes: [S(ellipse(cx, cy, rx, ry)), S(t, { sw: 2.2 })] };
};

/** デスク＋パソコン（調べる） */
export const desktopPC = () => ({
  w: 150, h: 110,
  strokes: [
    S('M10,74 L140,74 L124,84 L26,84 Z'), // 机の天板
    S('M26,84 L26,108', { sw: 2.2 }),
    S('M124,84 L124,108', { sw: 2.2 }),
    S('M14,76 L14,106', { sw: 2.2 }),
    S('M136,76 L136,106', { sw: 2.2 }),
    F('M78,32 L134,32 L134,68 L78,68 Z'), // モニタ
    S('M100,68 L100,74', { sw: 2.2 }),
    S('M90,74 L112,74', { sw: 2.2 }),
    S('M30,68 L70,68 L74,74 L26,74 Z'), // キーボード
    S('M36,70 L64,70', { sw: 1.4 }),
  ],
});

/** 歯科用チェア（横から見た図） */
export const dentalChair = () => ({
  w: 140, h: 112,
  strokes: [
    S('M2,60 L16,52 L23,64 L9,72 Z'), // ヘッドレスト
    S('M14,56 L56,32 L64,45 L22,69 Z'), // 背もたれ（倒れている）
    S('M60,45 L116,45 L116,59 L58,59 Z'), // 座面
    S('M116,47 L136,55 L133,67 L114,59 Z'), // レッグレスト
    S('M80,59 L80,88', { sw: 3.4 }), // 支柱
    S('M56,102 L104,102 L97,89 L63,89 Z'), // ベース
    S('M40,32 L58,13 L92,19', { sw: 2.2 }), // ライトアーム
    S(ellipse(104, 22, 13, 8)),
    S('M98,28 L110,28', { sw: 1.6 }),
  ],
});

/** カレンダー（当日） */
export const calendar = () => ({
  w: 130, h: 96,
  strokes: [
    S('M10,26 L120,20 L124,84 L14,90 Z'),
    S('M10,26 L120,20', { sw: 2.6 }),
    S('M12,40 L122,34', { sw: 2 }),
    S('M28,25 C24,12 32,6 34,14', { sw: 2.2 }),
    S('M50,24 C46,11 54,5 56,13', { sw: 2.2 }),
    S('M72,23 C68,10 76,4 78,12', { sw: 2.2 }),
    S('M94,22 C90,9 98,3 100,11', { sw: 2.2 }),
    S('M15,54 L123,48', { sw: 1.4 }),
    S('M16,68 L123,62', { sw: 1.4 }),
    S('M40,38 L42,88', { sw: 1.4 }),
    S('M70,37 L72,87', { sw: 1.4 }),
    S('M100,36 L102,86', { sw: 1.4 }),
    S(ellipse(56, 60, 16, 10), { sw: 2.8 }), // 「その日」に丸
  ],
});

/** 歯ブラシと歯みがき粉 */
export const toothbrush = () => ({
  w: 150, h: 60,
  strokes: [
    S('M40,30 L142,18 L144,28 L42,42 Z'), // 柄
    S('M12,26 L42,22 L44,40 L14,44 Z'), // ヘッド
    S('M16,26 L14,14', { sw: 2 }),
    S('M22,25 L20,13', { sw: 2 }),
    S('M28,24 L26,12', { sw: 2 }),
    S('M34,24 L32,12', { sw: 2 }),
    S('M40,23 L38,11', { sw: 2 }),
    S('M14,14 L40,11', { sw: 1.6 }),
    S('M20,8 C26,0 38,2 40,10 C34,6 26,6 20,8'), // 歯みがき粉
  ],
});

/** 木（時間の経過・年月） */
export const tree = () => ({
  w: 130, h: 140,
  strokes: [
    S('M52,134 C56,110 59,94 62,74'), // 幹（根元が太く、上へ細く）
    S('M78,134 C74,110 71,94 68,74'),
    S('M62,88 C55,82 49,74 45,66', { sw: 2 }), // 枝
    S('M68,84 C76,78 82,71 86,62', { sw: 2 }),
    S(
      'M30,54 C12,50 14,24 34,22 C36,8 60,0 72,12 C88,2 110,14 106,32 ' +
        'C122,40 118,60 100,60 C94,72 72,76 62,66 C48,76 30,70 30,54 Z'
    ),
    S('M50,40 C56,34 66,34 72,40', { sw: 1.5 }),
    S('M42,30 C48,26 54,26 58,30', { sw: 1.5 }),
    S('M78,26 C84,24 90,26 92,30', { sw: 1.5 }),
    S('M32,134 L98,134', { sw: 2 }),
  ],
});

/** 研究デスク（顕微鏡・本・モニタ） */
export const researchDesk = () => ({
  w: 170, h: 120,
  strokes: [
    S('M8,76 L162,76 L162,86 L8,86 Z'), // 天板
    S('M16,86 L16,116', { sw: 2.2 }),
    S('M154,86 L154,116', { sw: 2.2 }),
    S('M16,100 L154,100', { sw: 1.6 }),
    // 顕微鏡
    S('M22,74 L54,74 L52,68 L24,68 Z'),
    S('M34,68 L34,42', { sw: 2.4 }),
    S('M34,44 C34,32 46,30 46,42 L46,56'),
    S('M40,56 L52,56', { sw: 2 }),
    S('M44,42 L52,34', { sw: 2 }),
    // 本
    S(rect(66, 62, 34, 6)),
    S(rect(68, 56, 34, 6)),
    S(rect(66, 50, 34, 6)),
    // モニタ
    F('M116,36 L158,36 L158,64 L116,64 Z'),
    S('M137,64 L137,74', { sw: 2.2 }),
    S('M126,74 L148,74', { sw: 2.2 }),
    S('M122,42 L122,58', { sw: 1.4, fill: null }),
    S('M132,46 L132,58', { sw: 1.4 }),
    S('M142,40 L142,58', { sw: 1.4 }),
    S('M152,50 L152,58', { sw: 1.4 }),
  ],
});

/** 写真フレーム（中に笑顔） */
export const photoFrame = (smiling = true) => ({
  w: 100, h: 128,
  strokes: [
    S(rect(4, 4, 92, 120), { sw: 2.8 }),
    // 顔
    S(ellipse(50, 56, 24, 27)),
    F('M26,80 L26,52 C26,32 36,24 50,24 C64,24 74,32 74,52 L74,80 L65,80 L65,50 C65,40 59,36 50,36 C41,36 35,40 35,50 L35,80 Z'),
    ...(smiling
      ? [
          S('M38,56 Q43,51 48,56', { sw: 2 }),
          S('M52,56 Q57,51 62,56', { sw: 2 }),
          F('M40,66 Q50,80 60,66 Z'),
          S('M40,66 L60,66', { sw: 2 }),
        ]
      : [
          F(ellipse(42, 55, 2.4, 3)),
          F(ellipse(58, 55, 2.4, 3)),
          F(rect(41, 66, 18, 10)), // 口元を黒く（歯がない）
        ]),
    // 肩
    S('M22,124 C24,102 36,92 50,92 C64,92 76,102 78,124'),
  ],
});

/** 太い矢印。dir: 'down' | 'dl' | 'dr' */
export const arrow = (dir = 'down', len = 60) => {
  const body = 11, headW = 20, headL = 20;
  const d =
    `M${-body},0 L${body},0 L${body},${len - headL} L${headW},${len - headL} ` +
    `L0,${len} L${-headW},${len - headL} L${-body},${len - headL} Z`;
  const rot = dir === 'dl' ? 40 : dir === 'dr' ? -40 : 0;
  return { w: headW * 2, h: len, ox: 0, rot, strokes: [F(d)] };
};

/** シェブロン矢印（連続する下向き山） */
export const chevrons = (n = 3) => {
  const st = [];
  for (let i = 0; i < n; i++) {
    const y = i * 14;
    st.push(F(`M2,${y} L18,${y + 14} L34,${y} L34,${y + 7} L18,${y + 21} L2,${y + 7} Z`));
  }
  return { w: 36, h: n * 14 + 22, strokes: st };
};

/** チェックマーク */
export const check = () => ({
  w: 72, h: 72,
  strokes: [F('M6,32 L14,22 L28,42 L60,2 L68,12 L28,64 Z')],
});

/** キラキラ（4方向の輝き） */
export const sparkle = (r = 20) => ({
  w: r * 2, h: r * 2,
  strokes: [
    F(
      `M${r},0 L${r + r * 0.22},${r - r * 0.22} L${r * 2},${r} ` +
        `L${r + r * 0.22},${r + r * 0.22} L${r},${r * 2} ` +
        `L${r - r * 0.22},${r + r * 0.22} L0,${r} L${r - r * 0.22},${r - r * 0.22} Z`
    ),
  ],
});

/** All-on-4® ロゴ（手描き文字を線で再現） */
export const logoAllOn4 = () => ({
  w: 300, h: 92, isLogo: true,
  strokes: [],
});
