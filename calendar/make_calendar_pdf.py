#!/usr/bin/env python3
"""Google カレンダーの予定から月間カレンダー PDF（A4 横・1 か月 1 ページ）を生成する。

使い方:
    python3 make_calendar_pdf.py events.json 2026 8 9

events.json は Google Calendar API の events.list 相当（{"events": [...]}) を
1 つ以上まとめた配列でも単体でも可。
"""

import calendar
import html
import json
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

CHROME = "/opt/pw-browsers/chromium-1194/chrome-linux/chrome"

WEEKDAY_JA = ["日", "月", "火", "水", "木", "金", "土"]


def parse_events(sources):
    """(all_day_events, timed_events) を日付キーの辞書で返す。"""
    days = {}

    def add(d, item):
        days.setdefault(d, []).append(item)

    for src in sources:
        for ev in src.get("events", []):
            if ev.get("status") == "cancelled":
                continue
            title = ev.get("summary") or "(タイトルなし)"
            is_holiday = "holiday@group" in (ev.get("organizer", {}).get("email") or "")
            start, end = ev["start"], ev["end"]
            if "date" in start:  # 終日・複数日
                s = date.fromisoformat(start["date"][:10])
                e = date.fromisoformat(end["date"][:10]) - timedelta(days=1)
                if e < s:
                    e = s
                cur = s
                while cur <= e:
                    add(cur, {
                        "kind": "holiday" if is_holiday else "allday",
                        "sort": (0 if is_holiday else 1, 0, title),
                        "time": "",
                        "title": title,
                        "cont": cur != s,
                        "multi": s != e,
                    })
                    cur += timedelta(days=1)
            else:  # 時刻付き
                dt = start["dateTime"]
                d = date.fromisoformat(dt[:10])
                hhmm = dt[11:16]
                add(d, {
                    "kind": "timed",
                    "sort": (2, hhmm, title),
                    "time": hhmm,
                    "title": title,
                    "cont": False,
                    "multi": False,
                })

    for d in days:
        days[d].sort(key=lambda x: x["sort"])
    return days


def month_weeks(year, month):
    """日曜始まりの週リスト（各週 7 個の date）を返す。"""
    cal = calendar.Calendar(firstweekday=6)  # 6 = Sunday
    return cal.monthdatescalendar(year, month)


PT_MM = 0.3528          # 1pt = 0.3528mm
LINE_RATIO = 1.16       # 行送り
COL_W = 281.0 / 7       # A4 横（余白 8mm×2）を 7 列に分けた幅(mm)
MAX_LINES = 2           # 1 予定あたりの最大行数


def text_width(s):
    """全角 1.0 / 半角 0.5 として文字列の表示幅を数える。"""
    w = 0.0
    for ch in s:
        w += 0.5 if ch.isascii() and ch.isprintable() else 1.0
    return w


def fit_font_size(weeks, days, month, avail_mm):
    """すべての予定が各セルに収まる最大のフォントサイズ(pt)を探す。"""
    cells = []
    for week in weeks:
        for d in week:
            if d.month != month:
                continue
            items = days.get(d, [])
            if items:
                cells.append([
                    text_width(("↳ " if it["cont"] else "")
                               + (it["time"] + " " if it["time"] else "")
                               + it["title"])
                    for it in items
                ])
    if not cells:
        return 7.0

    size = 8.0
    while size > 4.6:
        char_mm = size * PT_MM
        per_line = max(4.0, (COL_W - 2.4) / char_mm)   # 1 行に入る全角文字数
        line_mm = size * PT_MM * LINE_RATIO
        ok = True
        for widths in cells:
            lines = sum(min(MAX_LINES, max(1, -(-w // per_line))) for w in widths)
            gaps = len(widths) * 0.35                   # 予定間のすき間(mm)
            if lines * line_mm + gaps > avail_mm:
                ok = False
                break
        if ok:
            return size
        size -= 0.1
    return 4.6


def render_month_html(year, month, days):
    weeks = month_weeks(year, month)
    rows = len(weeks)

    # 行数に応じて 1 セルあたりの高さを調整（A4 横に収める）
    grid_h = 176.0  # mm: ヘッダーと曜日行を除いた描画領域
    row_h = grid_h / rows
    avail = row_h - 5.4  # 日付表示ぶんを引いた予定用の高さ(mm)
    font_pt = fit_font_size(weeks, days, month, avail)
    chip_h = f"{font_pt * PT_MM * LINE_RATIO * MAX_LINES:.2f}mm"

    out = []
    out.append(f'<div class="page"><div class="title">{year}年 {month}月</div>')
    out.append('<table class="cal"><thead><tr>')
    for i, w in enumerate(WEEKDAY_JA):
        cls = "sun" if i == 0 else ("sat" if i == 6 else "")
        out.append(f'<th class="{cls}">{w}</th>')
    out.append("</tr></thead><tbody>")

    for week in weeks:
        out.append(f'<tr style="height:{row_h:.2f}mm">')
        for i, d in enumerate(week):
            outside = d.month != month
            items = [] if outside else days.get(d, [])
            is_holiday = any(x["kind"] == "holiday" for x in items)
            cls = ["cell"]
            if outside:
                cls.append("out")
            if i == 0 or is_holiday:
                cls.append("sun")
            elif i == 6:
                cls.append("sat")
            out.append(f'<td class="{" ".join(cls)}">')
            out.append(f'<div class="dnum">{d.day}</div>')
            if items:
                out.append('<div class="evs">')
                for it in items:
                    prefix = "↳ " if it["cont"] else ""
                    label = (
                        f'<span class="t">{html.escape(it["time"])}</span> '
                        if it["time"] else ""
                    )
                    out.append(
                        f'<div class="ev {it["kind"]}">{prefix}{label}'
                        f'{html.escape(it["title"])}</div>'
                    )
                out.append("</div>")
            out.append("</td>")
        out.append("</tr>")
    out.append("</tbody></table></div>")

    css = f"""
@page {{ size: A4 landscape; margin: 7mm 8mm; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; }}
body {{
  font-family: "IPAPGothic", "IPAGothic", "Noto Color Emoji", sans-serif;
  color: #1b1b1b;
}}
.page {{ width: 100%; }}
.title {{
  font-size: 15pt; font-weight: bold; letter-spacing: .06em;
  padding: 0 0 1.6mm 1mm; border-bottom: .7mm solid #24405e; margin-bottom: 1.6mm;
  color: #24405e;
}}
table.cal {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
th {{
  font-size: 8.5pt; padding: .8mm 0; background: #eef2f6; color: #33465c;
  border: .18mm solid #b9c4d0; font-weight: bold;
}}
th.sun {{ color: #b2201a; }}
th.sat {{ color: #1a4fa0; }}
td.cell {{
  border: .18mm solid #b9c4d0; vertical-align: top; padding: .5mm .5mm;
  overflow: hidden;
}}
td.out {{ background: #f7f8f9; }}
.dnum {{ font-size: 9pt; font-weight: bold; line-height: 1.05; padding-left: .4mm; }}
td.sun .dnum {{ color: #b2201a; }}
td.sat .dnum {{ color: #1a4fa0; }}
td.out .dnum {{ color: #bcc3ca; }}
.evs {{ margin-top: .5mm; }}
.ev {{
  font-size: {font_pt:.2f}pt; line-height: {LINE_RATIO}; max-height: {chip_h};
  display: -webkit-box; -webkit-line-clamp: {MAX_LINES}; -webkit-box-orient: vertical;
  overflow: hidden; word-break: break-all;
  padding: 0 .6mm; margin-bottom: .35mm; border-radius: .6mm;
}}
.ev .t {{ font-weight: bold; }}
.ev.holiday {{ background: #fbe3e1; color: #8f1712; font-weight: bold; }}
.ev.allday {{ background: #e3ecf7; color: #143a63; }}
.ev.timed {{ background: #eef1f2; color: #23303b; }}
.ev.timed .t {{ color: #2f6b4f; }}
"""
    return f"<!doctype html><meta charset='utf-8'><style>{css}</style>{''.join(out)}"


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    src_path, year = Path(sys.argv[1]), int(sys.argv[2])
    months = [int(m) for m in sys.argv[3:]]

    raw = json.loads(src_path.read_text())
    sources = raw if isinstance(raw, list) else [raw]
    days = parse_events(sources)

    outdir = src_path.parent
    for m in months:
        html_doc = render_month_html(year, m, days)
        hp = outdir / f"calendar_{year}_{m:02d}.html"
        pdf = outdir / f"calendar_{year}_{m:02d}.pdf"
        hp.write_text(html_doc)
        subprocess.run(
            [CHROME, "--headless", "--disable-gpu", "--no-sandbox",
             "--no-pdf-header-footer", f"--print-to-pdf={pdf}", hp.as_uri()],
            check=True, capture_output=True,
        )
        print(f"wrote {pdf}")


if __name__ == "__main__":
    main()
