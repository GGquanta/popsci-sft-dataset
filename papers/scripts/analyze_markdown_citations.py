#!/usr/bin/env python3
"""
扫描 papers/Markdown 下各篇 index.md，提取对 arXiv 编号的引用，
并报告「集合内」论文之间的有向引用边（去重、忽略自引）。
"""
from __future__ import annotations

import re
from pathlib import Path

# 新编号 YYMM.NNNNN(vN)?
RE_NEW = re.compile(
    r"(?:arXiv|arxiv)\s*:\s*(\d{4}\.\d{4,5})"
    r"|arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})"
    r"|\b(\d{4}\.\d{4,5})v?\d*\b"
)
# 旧编号 quant-ph/YYMMNNN
RE_OLD = re.compile(
    r"(?:arXiv|arxiv)\s*:\s*(quant-ph/\d{7})"
    r"|arxiv\.org/(?:abs|pdf)/(quant-ph/\d{7})"
    r"|(?:^|\s)(quant-ph/\d{7})v?\d*\b"
)


def folder_to_canonical(folder: str) -> str:
    """目录名 -> 规范 arXiv 串；与 build_citation_triples.py 中 stem_to_canonical 一致。"""
    m = re.match(r"^quant-ph_(\d{7})$", folder, re.I)
    if m:
        return f"quant-ph/{m.group(1)}"
    m = re.match(r"^(\d{4}\.\d{4,5})v\d+", folder)
    if m:
        return m.group(1)
    m = re.match(r"^(\d{7})v\d+", folder)
    if m:
        return f"quant-ph/{m.group(1)}"
    m = re.match(r"^(quant-ph/\d{7})$", folder, re.I)
    if m:
        return m.group(1).lower()
    return folder


def text_to_canonical_ids(text: str) -> set[str]:
    found: set[str] = set()
    for a, b, c in RE_NEW.findall(text):
        vid = a or b or c
        if vid:
            found.add(vid)
    for a, b, c in RE_OLD.findall(text):
        oid = (a or b or c).lower()
        if oid:
            found.add(oid)
    # 0411004 in body might appear without quant-ph — already caught by \d{4}\.\d{5} if dotted
    # Old IDs without prefix sometimes appear as 0411004 — not valid new format; skip ambiguous 7-digit
    return found


def main() -> None:
    root = Path(__file__).resolve().parent.parent / "Markdown"
    if not root.is_dir():
        print(f"未找到目录: {root}")
        return

    papers: dict[str, Path] = {}
    for d in sorted(root.iterdir()):
        if not d.is_dir():
            continue
        md = d / "index.md"
        if not md.is_file():
            continue
        cid = folder_to_canonical(d.name)
        papers[cid] = md

    edges: list[tuple[str, str, str]] = []
    for src_id, md_path in papers.items():
        body = md_path.read_text(encoding="utf-8", errors="replace")
        cited = text_to_canonical_ids(body)
        for t in cited:
            if t == src_id:
                continue
            if t in papers:
                edges.append((src_id, t, md_path.parent.name))

    # 去重 (src, tgt)
    seen = set()
    uniq = []
    for s, t, folder in edges:
        key = (s, t)
        if key in seen:
            continue
        seen.add(key)
        uniq.append((s, t, folder))

    print(f"扫描目录: {root}")
    print(f"集合内论文数（含 index.md 的子文件夹）: {len(papers)}")
    print(f"集合内互引边数（去重后）: {len(uniq)}\n")

    if not uniq:
        print("未发现集合内互引（正文中未匹配到其他论文的 arXiv 编号）。")
        print(
            "说明：PDF→Markdown 转换可能丢失参考文献区块格式；"
            "仅有数字 [12] 而无 arXiv 字符串时无法自动解析。"
        )
        return

    print("引用关系（引用方 → 被引方，括号内为引用方文件夹名）:\n")
    for s, t, folder in sorted(uniq):
        print(f"  {s} → {t}  （来自 {folder}/）")


if __name__ == "__main__":
    main()
