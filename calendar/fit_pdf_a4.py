#!/usr/bin/env python3
"""PDF の余白を自動で切り詰め、A4 横 1 ページにぴったり収めて印刷できる PDF を作る。

    python3 fit_pdf_a4.py 入力.pdf 出力.pdf [余白mm]

- 各ページの実際の描画範囲（白でない部分）を検出して切り抜く
- 縦横比を保ったまま A4 横（297×210mm）の余白内いっぱいに拡大・縮小して中央配置
- ビューアの既定を「実際のサイズ」にするため PrintScaling=None を設定
"""

import sys
from pathlib import Path

import pikepdf
import pypdfium2 as pdfium

A4_W, A4_H = 841.89, 595.28  # A4 横（pt）
RASTER_SCALE = 4             # 余白検出に使う解像度（1pt = 4px）
WHITE_CUTOFF = 235           # これより暗い画素を「内容あり」とみなす


def content_bbox(page, index):
    """ページの描画範囲を PDF 座標 (x0, y0, x1, y1) で返す。無地なら None。"""
    _, height = page.get_size()
    img = page.render(scale=RASTER_SCALE).to_pil().convert("L")
    bbox = img.point(lambda v: 255 if v < WHITE_CUTOFF else 0).getbbox()
    if bbox is None:
        return None
    minx, miny, maxx, maxy = bbox
    s = RASTER_SCALE
    return (minx / s, height - maxy / s, maxx / s, height - miny / s)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    margin = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
    m = margin * 72 / 25.4

    doc = pdfium.PdfDocument(src)
    boxes = [content_bbox(doc[i], i) for i in range(len(doc))]
    doc.close()

    with pikepdf.open(src) as pdf, pikepdf.new() as out:
        for i, page in enumerate(pdf.pages):
            box = boxes[i]
            if box is not None:
                # 元ページの見える範囲を内容だけに絞る
                for key in ("MediaBox", "CropBox", "TrimBox", "BleedBox", "ArtBox"):
                    page.obj[pikepdf.Name("/" + key)] = pikepdf.Array(
                        [round(v, 2) for v in box]
                    )
            blank = out.add_blank_page(page_size=(A4_W, A4_H))
            blank.add_overlay(
                page,
                pikepdf.Rectangle(m, m, A4_W - m, A4_H - m),
            )
        out.Root[pikepdf.Name("/ViewerPreferences")] = out.make_indirect(
            pikepdf.Dictionary(PrintScaling=pikepdf.Name("/None"))
        )
        out.save(dst)

    for i, box in enumerate(boxes):
        if box:
            w, h = (box[2] - box[0]) * 25.4 / 72, (box[3] - box[1]) * 25.4 / 72
            scale = min((A4_W - 2 * m) / (box[2] - box[0]),
                        (A4_H - 2 * m) / (box[3] - box[1]))
            print(f"p{i + 1}: 内容 {w:.1f}×{h:.1f}mm → "
                  f"{w * scale:.1f}×{h * scale:.1f}mm ({scale * 100:.1f}%)")
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
