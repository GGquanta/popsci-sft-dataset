#!/usr/bin/env python3
"""
从 papers/Markdown 与 papers/summary 下的 Markdown 抽取候选「实体」记号：
- 连续大写字母缩写（含 hyphen 连接）
- 常见 protocol / 攻击名（正则）
输出到 papers/entity/_entity_candidates.tsv（频数降序），供人工并入正式索引。
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 过滤常见非实体停用缩写与 Markdown 噪声
STOP = {
    "PDF", "HTML", "HTTP", "HTTPS", "URL", "RGB", "PNG", "JPG", "JPEG",
    "USA", "UK", "EU", "IEEE", "ACM", "DOI", "ISBN", "VOL", "NO",
    "ET", "AL", "VS", "OK", "API", "CLI", "GPU", "CPU", "RAM", "SSD",
    "OK", "FAIL", "TODO", "FIXME", "IMG", "SRC", "HREF", "REL",
}

RE_ACR = re.compile(r"\b[A-Z]{2,}(?:-[A-Z]{2,})*\b")
RE_MIXED = re.compile(
    r"\b(?:BB84|BBM92|MDI-QKD|CV-QKD|DV-QKD|DIQKD|CV-MDI-QKD|"
    r"BB84-type|SARG04|Ekert|CHSH|GKP|TMSV|PSTMSC|PSTMSV|"
    r"ETSI\d+|NPA|OTP)\b",
    re.I,
)


def iter_md_files() -> list[Path]:
    paths: list[Path] = []
    for base in (ROOT / "Markdown", ROOT / "summary"):
        if not base.is_dir():
            continue
        paths.extend(base.rglob("*.md"))
    return paths


def main() -> None:
    ctr: Counter[str] = Counter()
    for fp in iter_md_files():
        if fp.name.startswith("_"):
            continue
        text = fp.read_text(encoding="utf-8", errors="replace")
        for m in RE_ACR.finditer(text):
            w = m.group(0)
            if w in STOP or len(w) > 24:
                continue
            ctr[w] += 1
        for m in RE_MIXED.finditer(text):
            ctr[m.group(0)] += 1

    out_dir = ROOT / "entity"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "_entity_candidates.tsv"
    lines = ["count\tterm"]
    for term, c in ctr.most_common(400):
        lines.append(f"{c}\t{term}")
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {len(lines)-1} rows -> {out_path}")


if __name__ == "__main__":
    main()
