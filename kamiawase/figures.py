# -*- coding: utf-8 -*-
"""
図解（インラインSVG）。

元記事（大前歯科医院「快適超精密義歯成功の絶対条件は『咬み合わせ』」）は
CT画像と模式図で説明していますが、他院の画像は使えません。
そこで、同じことを説明するための模式図をSVGで描き起こしています。

方針
  ・写真ではなく模式図であることが分かる描き方にする（誤解を招かないため）
  ・図だけで意味が通るよう、図中に日本語ラベルを入れる
  ・スマートフォンでも文字が読めるよう、viewBox を横440前後に抑え、
    図中の文字サイズを15〜17（ユーザー単位）に取る
  ・role="img" + <title>/<desc> で読み上げにも対応する
"""

from __future__ import annotations

# 配色（style.css のトーンに合わせています）
BONE_BASE = "#e9ded2"      # もともとの顎の骨
BONE_BASE_L = "#c9b39d"
BONE_ALV = "#f0c4a0"       # 歯槽骨（歯を支える骨）
BONE_ALV_L = "#d99f74"
TOOTH = "#ffffff"
TOOTH_L = "#c2ab97"
DEV = "#fbeee7"        # 入れ歯などの装置
DEV_L = "#d3ab94"
GUM = "#e79a92"
INK = "#2e2621"
INK_SOFT = "#5e524b"
DEEP = "#6e2814"
ACCENT = "#2f7a64"
ALERT = "#a32820"


def _wrap(view_box: str, title: str, desc: str, body: str) -> str:
    return (
        f'<svg viewBox="{view_box}" role="img" aria-labelledby="{_uid(title)}-t {_uid(title)}-d" '
        f'xmlns="http://www.w3.org/2000/svg">\n'
        f'  <title id="{_uid(title)}-t">{title}</title>\n'
        f'  <desc id="{_uid(title)}-d">{desc}</desc>\n'
        f"{body}"
        f"</svg>\n"
    )


_UIDS: dict[str, str] = {}


def _uid(key: str) -> str:
    if key not in _UIDS:
        _UIDS[key] = f"fig{len(_UIDS) + 1}"
    return _UIDS[key]


def figure(title: str, svg: str, caption: str) -> str:
    """図版ブロック（見出し＋SVG＋キャプション）"""
    return (
        '<figure class="figure">\n'
        f'  <p class="figure__title">{title}</p>\n'
        f"{svg}"
        f'  <figcaption class="figure__cap">{caption}</figcaption>\n'
        "</figure>\n"
    )


# ---------------------------------------------------------------------------
# 図1 ── 顎の骨は2層になっている／歯を失うと上の層から減る
# ---------------------------------------------------------------------------
def _bone_row(b: int, label: str, alv_top: str, teeth: bool, concave: bool) -> str:
    """b … この行の基準Y。alv_top … 歯槽骨の上面を表すパス"""
    out = [f'  <text x="0" y="{b + 16}" font-size="17" font-weight="700" fill="{DEEP}">{label}</text>\n']

    # もともとの顎の骨（下の層）
    out.append(
        f'  <path d="M20,{b + 150} L420,{b + 150} L420,{b + 108} '
        f'Q220,{b + 100} 20,{b + 108} Z" fill="{BONE_BASE}" stroke="{BONE_BASE_L}" stroke-width="1.5"/>\n'
    )
    # 歯槽骨（上の層）
    out.append(f'  <path d="{alv_top}" fill="{BONE_ALV}" stroke="{BONE_ALV_L}" stroke-width="1.5"/>\n')

    # 歯肉（の輪郭）
    if concave:
        gum = f"M20,{b + 96} Q220,{b + 116} 420,{b + 96}"
    elif teeth:
        gum = f"M20,{b + 66} Q220,{b + 54} 420,{b + 66}"
    else:
        gum = f"M20,{b + 74} Q220,{b + 62} 420,{b + 74}"
    out.append(f'  <path d="{gum}" fill="none" stroke="{GUM}" stroke-width="5" stroke-linecap="round"/>\n')

    # 歯
    if teeth:
        for cx in (110, 220, 330):
            out.append(
                f'  <path d="M{cx - 26},{b + 68} L{cx - 26},{b + 38} Q{cx},{b + 24} {cx + 26},{b + 38} '
                f'L{cx + 26},{b + 68} Z" fill="{TOOTH}" stroke="{TOOTH_L}" stroke-width="1.5"/>\n'
                f'  <path d="M{cx - 17},{b + 68} L{cx},{b + 104} L{cx + 17},{b + 68} Z" '
                f'fill="{TOOTH}" stroke="{TOOTH_L}" stroke-width="1.5"/>\n'
            )
        # 歯槽骨の高さ（実測でおよそ6ミリ）
        out.append(
            f'  <g stroke="{DEEP}" stroke-width="1.4" fill="none">\n'
            f'    <path d="M62,{b + 68} V{b + 108}"/>\n'
            f'    <path d="M56,{b + 72} L62,{b + 66} L68,{b + 72}"/>\n'
            f'    <path d="M56,{b + 104} L62,{b + 110} L68,{b + 104}"/>\n'
            f"  </g>\n"
            f'  <text x="72" y="{b + 93}" font-size="15" font-weight="700" fill="{DEEP}">約6ミリ</text>\n'
        )
    return "".join(out)


def fig_bone() -> str:
    rows = [
        (
            30, "① 歯があるとき",
            f"M20,{30 + 108} Q220,{30 + 100} 420,{30 + 108} L420,{30 + 68} Q220,{30 + 56} 20,{30 + 68} Z",
            True, False,
        ),
        (
            215, "② 歯を失って、間もないころ",
            f"M20,{215 + 108} Q220,{215 + 100} 420,{215 + 108} L420,{215 + 76} Q220,{215 + 64} 20,{215 + 76} Z",
            False, False,
        ),
        (
            400, "③ 支える力がないまま、時間が経ったとき",
            f"M20,{400 + 108} Q220,{400 + 100} 420,{400 + 108} L420,{400 + 100} Q220,{400 + 120} 20,{400 + 100} Z",
            False, True,
        ),
    ]
    body = "".join(_bone_row(*r) for r in rows)

    # 凡例
    body += (
        f'  <g font-size="14" fill="{INK_SOFT}">\n'
        f'    <rect x="20" y="562" width="16" height="12" fill="{BONE_ALV}" stroke="{BONE_ALV_L}"/>\n'
        f'    <text x="43" y="573">歯槽骨（歯を支えるための骨）</text>\n'
        f'    <rect x="250" y="562" width="16" height="12" fill="{BONE_BASE}" stroke="{BONE_BASE_L}"/>\n'
        f'    <text x="273" y="573">もともとの顎の骨</text>\n'
        f"  </g>\n"
    )
    return _wrap(
        "0 0 440 590",
        "顎の骨は2層。歯を失うと、上の層（歯槽骨）から減っていく",
        "顎の骨の断面を3つ並べた模式図。①歯があるときは、もともとの顎の骨の上に高さ約6ミリの歯槽骨があり、"
        "そこに歯が植わっている。②歯を失うと歯槽骨がやや低くなる。"
        "③支える力がないまま時間が経つと歯槽骨はほとんど失われ、土手がくぼんだ形になる。",
        body,
    )


# ---------------------------------------------------------------------------
# 図2 ── 顎の関節の位置
# ---------------------------------------------------------------------------
def _joint_row(b: int, label: str, cx: int, cy_off: int, ghost: bool) -> str:
    """b … この行の基準Y。cx / cy_off … 下顎頭の中心（cy_off は b からの相対値）。

    頭の骨（側頭骨）の下側の輪郭を、後ろ（右）から前（左）へ向かって
      平ら → くぼみ（下顎窩／上に凹む） → 出っぱり（関節結節／下に凸） → 平ら
    と描いています。
    """
    cy = b + cy_off
    skull = (
        f"M40,{b + 34} H320 V{b + 119} "
        f"C280,{b + 119} 258,{b + 78} 216,{b + 78} "    # くぼみ（下顎窩）の天井へ
        f"C180,{b + 78} 172,{b + 140} 140,{b + 140} "   # 前の斜面を下り、出っぱり（関節結節）へ
        f"C110,{b + 140} 96,{b + 112} 60,{b + 112} "    # ふたたび上がる
        f"H40 Z"
    )
    out = [
        f'  <text x="0" y="{b + 14}" font-size="17" font-weight="700" fill="{DEEP}">{label}</text>\n',
        f'  <path d="{skull}" fill="{BONE_BASE}" stroke="{BONE_BASE_L}" stroke-width="1.5"/>\n',
        f'  <text x="52" y="{b + 66}" font-size="14" fill="{INK_SOFT}">頭の骨（側頭骨）</text>\n',
    ]
    if ghost:
        # 本来あるべき位置と、そこからのずれ
        out.append(
            f'  <circle cx="206" cy="{b + 102}" r="24" fill="none" stroke="{ACCENT}" '
            f'stroke-width="2" stroke-dasharray="5 4"/>\n'
            f'  <path d="M198,{b + 126} Q182,{b + 142} 170,{b + 148}" stroke="{ALERT}" '
            f'stroke-width="2.4" fill="none"/>\n'
            f'  <path d="M180,{b + 138} L167,{b + 150} L182,{b + 152} Z" fill="{ALERT}"/>\n'
        )
    # 下顎の枝と下顎頭（顎の関節をつくっている、下顎側の部分）
    out.append(
        f'  <path d="M{cx - 13},{cy} L{cx - 13},{b + 186} Q{cx},{b + 198} {cx + 13},{b + 186} '
        f'L{cx + 13},{cy} Z" fill="{BONE_ALV}" stroke="{BONE_ALV_L}" stroke-width="1.5"/>\n'
        f'  <circle cx="{cx}" cy="{cy}" r="24" fill="{BONE_ALV}" stroke="{BONE_ALV_L}" stroke-width="1.5"/>\n'
    )
    return "".join(out)


def fig_joint() -> str:
    body = _joint_row(0, "◯ 顎の関節が、よい位置にあるとき", 206, 102, False)
    body += (
        f'  <text x="238" y="58" font-size="13.5" fill="{INK_SOFT}">くぼみ（下顎窩）</text>\n'
        f'  <path d="M252,64 L232,82" stroke="{INK_SOFT}" stroke-width="1.2" fill="none"/>\n'
        f'  <text x="60" y="152" font-size="13.5" fill="{INK_SOFT}">出っぱり（関節結節）</text>\n'
        f'  <path d="M124,143 L136,136" stroke="{INK_SOFT}" stroke-width="1.2" fill="none"/>\n'
        f'  <text x="30" y="224" font-size="14.5" fill="{ACCENT}">'
        f"下顎頭（＝下顎の先）が、くぼみの最も上に収まっています</text>\n"
    )
    body += _joint_row(250, "△ 顎の関節が、前にずれているとき", 158, 154, True)
    body += (
        f'  <text x="240" y="336" font-size="13.5" fill="{ACCENT}">点線＝本来の位置</text>\n'
        f'  <path d="M252,342 L226,356" stroke="{ACCENT}" stroke-width="1.2" fill="none"/>\n'
        f'  <text x="30" y="474" font-size="14.5" fill="{ALERT}">'
        f"本来の位置から前へ下り、くぼみの前の斜面に乗っています</text>\n"
    )
    return _wrap(
        "0 0 440 492",
        "顎の関節の位置。よい位置と、前にずれた位置",
        "顎の関節の模式図を2つ並べたもの。上は、下顎の先（下顎頭）が頭の骨のくぼみの最も上に収まっている状態。"
        "下は、下顎頭がくぼみから前の斜面へ下りて、前方にずれている状態。点線が本来の位置を示している。",
        body,
    )


# ---------------------------------------------------------------------------
# 図3 ── ずれた位置のまま噛むと、力が一点に集まる
# ---------------------------------------------------------------------------
def fig_force() -> str:
    # 下顎まわりは、後ろ（右）が持ち上がる様子を出すため、わずかに回転させています。
    lower = (
        f'  <g transform="rotate(-3.2 200 150)">\n'
        f'    <path d="M52,128 H348 V154 H52 Z" fill="{DEV}" stroke="{DEV_L}" stroke-width="1.6"/>\n'
        f'    <path d="M40,154 H360 V194 H40 Z" fill="{BONE_ALV}" stroke="{BONE_ALV_L}" stroke-width="1.5"/>\n'
        f'    <circle cx="374" cy="166" r="20" fill="{BONE_ALV}" stroke="{BONE_ALV_L}" stroke-width="1.5"/>\n'
        f'    <text x="52" y="180" font-size="15" fill="{INK}">下顎</text>\n'
        f'    <text x="150" y="147" font-size="14" fill="{INK_SOFT}">下の装置</text>\n'
        f"  </g>\n"
    )
    body = (
        # 上顎と、上の装置
        f'  <path d="M40,56 H360 V96 H40 Z" fill="{BONE_BASE}" stroke="{BONE_BASE_L}" stroke-width="1.5"/>\n'
        f'  <text x="52" y="82" font-size="15" fill="{INK}">上顎（頭の骨の一部）</text>\n'
        f'  <path d="M52,96 H348 V122 H52 Z" fill="{DEV}" stroke="{DEV_L}" stroke-width="1.6"/>\n'
        f'  <text x="150" y="114" font-size="14" fill="{INK_SOFT}">上の装置</text>\n'
        # 本来、平らに当たるはずの面
        f'  <path d="M52,125 H348" stroke="{ACCENT}" stroke-width="1.6" stroke-dasharray="6 5" fill="none"/>\n'
        + lower
        # 前のほうは浮く（すき間ができる）
        + f'  <g stroke="{INK_SOFT}" stroke-width="1.3" fill="none">\n'
        f'    <path d="M96,123 V135"/>\n'
        f'    <path d="M92,127 L96,122 L100,127"/><path d="M92,131 L96,136 L100,131"/>\n'
        f"  </g>\n"
        f'  <text x="40" y="240" font-size="14" fill="{INK_SOFT}">前のほうは浮きます</text>\n'
        f'  <path d="M78,228 L94,140" stroke="{INK_SOFT}" stroke-width="1.2" fill="none"/>\n'
        # 咬む筋肉の力
        f'  <path d="M292,268 V214" stroke="{ACCENT}" stroke-width="3" fill="none"/>\n'
        f'  <path d="M282,224 L292,208 L302,224 Z" fill="{ACCENT}"/>\n'
        f'  <text x="196" y="286" font-size="15" font-weight="700" fill="{ACCENT}">'
        f"咬む筋肉が引き上げる</text>\n"
        # 力の集中点
        f'  <circle cx="330" cy="126" r="9" fill="{ALERT}"/>\n'
        f'  <g stroke="{ALERT}" stroke-width="2.5" fill="none">\n'
        f'    <path d="M330,110 V100"/><path d="M346,118 L357,110"/><path d="M314,118 L303,110"/>\n'
        f"  </g>\n"
        f'  <text x="128" y="30" font-size="15" font-weight="700" fill="{ALERT}">'
        f"後ろ側が先に当たり、ここに力が集まります</text>\n"
        f'  <path d="M330,38 Q346,74 331,114" stroke="{ALERT}" stroke-width="1.4" fill="none"/>\n'
        # 凡例
        f'  <text x="40" y="312" font-size="13.5" fill="{ACCENT}">'
        f"緑の点線＝本来、平らに当たるはずの面</text>\n"
    )
    return _wrap(
        "0 0 440 330",
        "顎の位置がずれたまま噛むと、装置の一か所だけに力が集まる",
        "上顎と下顎のあいだに上下の装置が挟まっている模式図。咬む筋肉が下顎を引き上げると、"
        "顎の関節に近い後ろ側が先に持ち上がり、上下の装置は平らに当たらず、"
        "後ろ側の一か所だけが強く当たって、そこに力が集中することを示している。",
        body,
    )
