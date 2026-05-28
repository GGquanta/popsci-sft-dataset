#!/usr/bin/env python3
"""Generate reproducible user prompts from literature intermediate JSON files."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

TASK_TEMPLATES = {
    "structured_summary": (
        "请根据下列材料，按「背景—方法—主要结果—局限」四段概括，每段 2–4 句。\n\n【材料】\n{body}"
    ),
    "extract_key_claims": (
        "从下列材料中列出 3–5 条可核对主张，每条一行，格式：主张｜依据片段编号。\n\n【材料】\n{body}"
    ),
    "term_glossary": (
        "根据下列材料与术语提示，输出 Markdown 表格：术语｜英文｜一句定义。\n\n"
        "【术语提示】\n{terms}\n\n【材料】\n{body}"
    ),
    "rewrite_popsci": (
        "将下列专家向段落改写为面向公众的科普短文（约 200 字），并单独列出 1 条「容易误解之处」。\n\n"
        "【专家向段落】\n{body}"
    ),
    "qa_grounded": (
        "仅根据下列材料回答问题。若材料不足以回答，请明确说明「材料未提及」。\n\n"
        "【问题】{question}\n\n【材料】\n{body}"
    ),
}


def load_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def section_text(sections: dict, max_chars: int = 6000) -> str:
    parts = []
    for sec in sections.get("sections", []):
        parts.append(f"## {sec.get('title', '')}\n{sec.get('text', '')}")
    text = "\n\n".join(parts)
    return text[:max_chars]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--literature-dir", type=Path, required=True)
    parser.add_argument("--task", choices=list(TASK_TEMPLATES.keys()), required=True)
    parser.add_argument("--question", default="本文的核心贡献是什么？")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    stem = args.literature_dir.name
    sections = load_json(args.literature_dir / "sections.json")
    body = section_text(sections)

    terms = ""
    ent_path = args.literature_dir / "entities.json"
    if ent_path.exists():
        ent = load_json(ent_path)
        terms = ", ".join(e.get("label_zh", e.get("id", "")) for e in ent.get("terms", [])[:12])

    tpl = TASK_TEMPLATES[args.task]
    user_content = tpl.format(body=body, terms=terms or "（无）", question=args.question)

    record = {
        "paper_stem": stem,
        "task_type": args.task,
        "user_content": user_content,
    }
    args.out.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote prompt draft -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
