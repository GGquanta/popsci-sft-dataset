#!/usr/bin/env python3
"""
将 papers/PDF 中的论文 PDF 转为 Markdown，输出到 papers/Markdown-from-PDF/<stem>/。

依赖：在仓库根目录 venv 中已安装 pymupdf、html2text
  python3 -m venv .venv-pdf-md && .venv-pdf-md/bin/pip install pymupdf html2text
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import fitz
import html2text


# 过小的位图多为版式/抗锯齿杂点，略过以减轻噪音
_MIN_IMAGE_PIXELS = 64
# 单张图超过此面积可能是整页光栅化，仍保留但可在后期人工筛除
_MAX_IMAGE_PIXELS = 50_000_000


def make_converter() -> html2text.HTML2Text:
    h = html2text.HTML2Text()
    h.body_width = 0
    h.ignore_links = False
    h.ignore_images = True
    h.unicode_snob = True
    h.skip_internal_links = True
    return h


def should_keep_image(w: int, h: int) -> bool:
    a = w * h
    return _MIN_IMAGE_PIXELS <= a <= _MAX_IMAGE_PIXELS


def convert_one(
    pdf_path: Path,
    out_root: Path,
    h: html2text.HTML2Text,
) -> tuple[bool, str]:
    stem = pdf_path.stem
    paper_dir = out_root / stem
    assets_dir = paper_dir / "assets"
    paper_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(exist_ok=True)

    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        return False, f"无法打开：{e}"

    lines: list[str] = [
        f"# {stem}\n\n",
        "> **转换说明**：本文由 `papers/scripts/pdf_to_markdown.py` 自 PDF 自动生成。"
        " 正文以 HTML 中间表示经 html2text 得到；**行内公式**多数来自原文字体 glyph，在 Markdown 中可能显示为 Unicode 数学字符或断行，"
        " **请以原始 PDF 为准**。\n\n",
        f"> 源文件：`papers/PDF/{pdf_path.name}`\n\n",
        "---\n\n",
    ]

    xref_to_fname: dict[int, str] = {}
    next_img = 0

    try:
        for page_num in range(len(doc)):
            page = doc[page_num]
            html = page.get_text("html")
            md_page = h.handle(html).strip()
            n = page_num + 1
            lines.append(f"## 第 {n} 页\n\n")
            lines.append(md_page + "\n\n")

            for img in page.get_images(full=True):
                xref = img[0]
                if xref in xref_to_fname:
                    # 同一 xref 在跨页/跨对象中复用时只保留首次引用
                    continue
                try:
                    info = doc.extract_image(xref)
                except Exception:
                    continue
                w, h_px = info.get("width", 0), info.get("height", 0)
                if not should_keep_image(w, h_px):
                    continue
                raw = info.get("image")
                if not raw:
                    continue
                ext = info.get("ext", "png")
                if ext == "jpeg":
                    ext = "jpg"
                next_img += 1
                fname = f"img_{next_img:04d}_xref{xref}.{ext}"
                fpath = assets_dir / fname
                fpath.write_bytes(raw)
                xref_to_fname[xref] = fname
                lines.append(
                    f"![第 {n} 页图像（宽×高={w}×{h_px}）](./assets/{fname})\n\n"
                )

            lines.append("\n---\n\n")
    finally:
        doc.close()

    index_path = paper_dir / "index.md"
    index_path.write_text("".join(lines), encoding="utf-8")
    return True, str(index_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="PDF → Markdown（论文批处理）")
    parser.add_argument(
        "--pdf-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "PDF",
        help="PDF 目录",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "Markdown-from-PDF",
        help="Markdown 输出根目录",
    )
    parser.add_argument(
        "--only",
        type=str,
        default="",
        help="仅处理单个文件名（不含路径），如 0411004v4.pdf",
    )
    args = parser.parse_args()

    pdf_dir: Path = args.pdf_dir
    out_root: Path = args.out
    if not pdf_dir.is_dir():
        print(f"错误：找不到 PDF 目录 {pdf_dir}", file=sys.stderr)
        return 1

    out_root.mkdir(parents=True, exist_ok=True)
    h = make_converter()

    pdfs = sorted(pdf_dir.glob("*.pdf"))
    if args.only:
        pdfs = [pdf_dir / args.only]
        if not pdfs[0].is_file():
            print(f"错误：找不到 {pdfs[0]}", file=sys.stderr)
            return 1

    ok, fail = 0, 0
    for pdf in pdfs:
        good, msg = convert_one(pdf, out_root, h)
        if good:
            ok += 1
            print(f"[OK] {pdf.name} → {msg}")
        else:
            fail += 1
            print(f"[FAIL] {pdf.name}: {msg}", file=sys.stderr)

    print(f"\n完成：成功 {ok}，失败 {fail}。")
    return 0 if fail == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
