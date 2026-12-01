#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 PDF 自动裁切插图（基于 PyMuPDF 的版式分析）。

思路：
1. 找到以 "Figure N.M" 开头的图题文本块；
2. 图题通常在图下方，取图题上方、上一段正文以下的区域；图题在上方时取下方区域；
3. 在该纵向带内合并矢量图形、位图与短文本块的包围盒，左右按正文栏宽裁剪；
4. 300 dpi 渲染后用 Pillow 去掉四周留白。

用法：
    python scripts/crop_figures.py --pdf book.pdf --chapter 6 [--only 6.1,6.3]
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DPI = 300

sys.path.insert(0, os.environ.get("PDF_LIBS", "/tmp/pdflibs"))
import pymupdf  # noqa: E402
from PIL import Image  # noqa: E402


def chapter_range(doc, chapter_no):
    toc = doc.get_toc()
    starts = []
    for level, title, page in toc:
        if re.match(r"^(Chapter\s+\d+|\d+\.)\s", title):
            starts.append((title, page))
    for i, (title, page) in enumerate(starts):
        if re.match(r"^(?:Chapter\s+%d\s|%d\.\s)" % (chapter_no, chapter_no), title):
            end = starts[i + 1][1] - 1 if i + 1 < len(starts) else doc.page_count
            return page - 1, end
    raise SystemExit("未找到第 %d 章" % chapter_no)


def is_prose(page, b):
    """判断文本块是否为正文段落（用于确定插图上下边界）。"""
    if b[6] != 0:
        return False
    txt = b[4].strip()
    toks = txt.split()
    words = len(toks)
    width = b[2] - b[0]
    if b[1] < 60:  # 页眉
        return False
    if width < 0.55 * page.rect.width or words < 18:
        return False
    # 表格式内容：编号条目、PGP 报文、字母替换表等
    if re.match(r"^(\d+\.\s|-{2,}|BEGIN|Plaintext|Ciphertext|Key|Message)", txt):
        return False
    avg = sum(len(t) for t in toks) / max(1, words)
    if avg < 3.2:  # 单字母/短标记密布，是图表而非正文
        return False
    return bool(re.search(r"[a-z]{3,}\s+[a-z]{3,}", txt))


def content_rect(page, y0, y1, blocks, header_bottom):
    """纵向带 [y0, y1] 内所有内容的包围盒（不含页眉与正文）。"""
    rects = []
    for d in page.get_drawings():
        r = d["rect"]
        if r.y1 > y0 and r.y0 < y1 and r.width > 1 and r.height > 1:
            rects.append(r)
    for img in page.get_images(full=True):
        for r in page.get_image_rects(img[0]):
            if r.y1 > y0 and r.y0 < y1:
                rects.append(r)
    for b in blocks:
        if b[6] != 0 or b[1] < header_bottom:
            continue
        r = pymupdf.Rect(b[:4])
        if r.y1 > y0 and r.y0 < y1:
            rects.append(r)
    if not rects:
        return None
    rect = rects[0]
    for r in rects[1:]:
        rect |= r
    return rect


def figure_rect(page, cap_block, blocks):
    cap_top, cap_bottom = cap_block[1], cap_block[3]
    header_bottom = page.rect.y0 + 58
    prose = [b for b in blocks if is_prose(page, b)]

    def band(lo, hi):
        lo = max(lo, header_bottom)
        if hi - lo < 30:
            return None
        rect = content_rect(page, lo, hi, blocks, header_bottom)
        if rect is None or rect.height < 25 or rect.width < 60:
            return None
        return pymupdf.Rect(rect.x0, lo, rect.x1, hi)

    # 图题上方：从上一段正文（或页眉）到图题
    above_prose = [b[3] for b in prose if b[3] <= cap_top - 4]
    above = band(max(above_prose) + 8 if above_prose else header_bottom, cap_top - 3)

    # 图题下方：从图题底到下一段正文（或页脚）
    below_prose = [b[1] for b in prose if b[1] >= cap_bottom + 4]
    below = band(cap_bottom + 8, min(below_prose) - 8 if below_prose else page.rect.y1 - 40)

    # 本书图题一律在图下方：优先取上方区域；上方过小（图题在上方）时才取下方
    if above is not None and above.height >= 60:
        rect = above
    elif below is not None:
        rect = below
    elif above is not None:
        rect = above
    else:
        return None
    rect = pymupdf.Rect(rect.x0 - 6, rect.y0 + 2, rect.x1 + 6, rect.y1 - 2)
    rect &= page.rect
    return rect


def autocrop(path: Path, pad: int = 10):
    img = Image.open(path).convert("RGB")
    gray = img.convert("L")
    bw = gray.point(lambda v: 0 if v > 247 else 255)
    box = bw.getbbox()
    if box is None:
        return
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(img.width, x1 + pad), min(img.height, y1 + pad)
    if (x1 - x0) >= img.width * 0.98 and (y1 - y0) >= img.height * 0.98:
        out = img
    else:
        out = img.crop((x0, y0, x1, y1))
    if out.width > 1600:
        out = out.resize((1600, round(out.height * 1600 / out.width)), Image.LANCZOS)
    out.save(path, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--chapter", type=int, required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--stop-at", type=int, default=0, help="只处理到该 PDF 页（1 基），用于跳过习题")
    args = ap.parse_args()

    doc = pymupdf.open(args.pdf)
    start, end = chapter_range(doc, args.chapter)
    if args.stop_at:
        end = min(end, args.stop_at)
    out_dir = Path(args.out) if args.out else ROOT / "images" / ("ch%02d" % args.chapter)
    out_dir.mkdir(parents=True, exist_ok=True)
    only = set(x.strip() for x in args.only.split(",") if x.strip())

    done = set()
    count = 0
    for pno in range(start, end):
        page = doc[pno]
        blocks = page.get_text("blocks")
        for b in blocks:
            if b[6] != 0:
                continue
            text = b[4].strip()
            m = re.match(r"^Figure\s+%d\.(\d+)\s*([♦\u2666:|])?" % args.chapter, text)
            if not m:
                continue
            # 排除正文中以 "Figure 1.13 illustrates ..." 开头的段落
            rest = text[m.end():].strip()
            if m.group(2) is None and (not rest[:1].isupper() or re.match(
                    r"^(shows|illustrates|provides|gives|presents|depicts|indicates|summarizes|contains|is|are)\b",
                    rest, re.I)):
                continue
            if m.group(2) is None and (len(text.split()) > 45 or (b[3] - b[1]) > 70):
                continue
            no = "%d.%s" % (args.chapter, m.group(1))
            if only and no not in only:
                continue
            if no in done:
                continue
            rect = figure_rect(page, b, blocks)
            if rect is None:
                print("!! 无法定位", no, "p%d" % (pno + 1))
                continue
            pix = page.get_pixmap(clip=rect, dpi=DPI)
            out = out_dir / ("fig-%d-%s.png" % (args.chapter, m.group(1)))
            pix.save(out)
            autocrop(out)
            done.add(no)
            count += 1
            im = Image.open(out)
            print("图 %-6s p%-4d -> %-16s %dx%d" % (no, pno + 1, out.name, im.width, im.height))
    print("完成", count, "张；未裁：", sorted(only - done) if only else "无")


if __name__ == "__main__":
    main()
