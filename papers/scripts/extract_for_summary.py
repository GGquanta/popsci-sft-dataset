#!/usr/bin/env python3
"""从 papers/Markdown/*/index.md 抽取标题、摘要块与正文抽样，供生成中文概括。"""
from __future__ import annotations

import json
import re
from pathlib import Path


def strip_conversion_header(text: str) -> str:
    """去掉自动生成说明块。"""
    lines = text.splitlines()
    out: list[str] = []
    skip = False
    for line in lines:
        if line.startswith("# ") and not skip:
            out.append(line)
            continue
        if line.startswith("> **转换说明") or line.startswith("> **č"):
            skip = True
            continue
        if skip and line.startswith("---") and out and out[-1].strip() == "":
            skip = False
            continue
        if not skip:
            out.append(line)
    return "\n".join(out)


def find_title(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("# ") and not line.startswith("# ##"):
            return line[2:].strip()
    return ""


def extract_abstract(text: str) -> str:
    """启发式：抓取 Abstract / ABSTRACT 段落到下一个明显分段。"""
    t = strip_conversion_header(text)
    patterns = [
        r"\*\*Abstract\*\*\s*\n(.+?)(?=\n## |\n\*\*[0-9]|\n\n\n|\nIntroduction|\nINTRODUCTION|\n1\\. |\nI\\. )",
        r"\bABSTRACT\s*\n(.+?)(?=\n\d+\\\.\s+INTRODUCTION|\n1\\\.\s+|\n## |\n\n\n)",
        r"\bAbstract\s*\n(.+?)(?=\nPACS|\nKeywords|\nQuantum key|\n## |\n\n\n)",
    ]
    for pat in patterns:
        m = re.search(pat, t, re.DOTALL | re.IGNORECASE)
        if m:
            block = m.group(1).strip()
            block = re.sub(r"\n{3,}", "\n\n", block)
            if len(block) > 80:
                return block[:12000]
    # 无明确 Abstract：取首个实质小节前几段
    m = re.search(r"## 第 1 页\s*\n\n(.{200,8000}?)(?=\n---|\n## 第 2 页)", t, re.DOTALL)
    if m:
        return m.group(1).strip()[:8000]
    return ""


def body_tail_sample(text: str, max_chars: int = 12000) -> str:
    """文末抽样（结语、讨论常见于此）。"""
    t = strip_conversion_header(text)
    if len(t) <= max_chars:
        return t[-max_chars:]
    return t[-max_chars:]


def body_mid_sample(text: str, start: int = 15000, span: int = 8000) -> str:
    t = strip_conversion_header(text)
    if len(t) <= start + span:
        return t[len(t) // 3 : len(t) // 3 + span]
    return t[start : start + span]


def main() -> None:
    root = Path(__file__).resolve().parent.parent / "Markdown"
    rows: list[dict[str, str | int]] = []
    for d in sorted(root.iterdir()):
        if not d.is_dir():
            continue
        md = d / "index.md"
        if not md.is_file():
            continue
        raw = md.read_text(encoding="utf-8", errors="replace")
        stem = d.name
        ab = extract_abstract(raw)
        rows.append(
            {
                "stem": stem,
                "title_en": find_title(raw),
                "chars_total": len(raw),
                "abstract_en": ab,
                "tail_en": body_tail_sample(raw, 6000),
                "mid_en": body_mid_sample(raw, 20000, 6000),
            }
        )
    out = Path(__file__).resolve().parent.parent / "summary" / "_extract_manifest.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(rows)} entries -> {out}")


if __name__ == "__main__":
    main()
