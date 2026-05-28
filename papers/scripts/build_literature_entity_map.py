#!/usr/bin/env python3
"""
依据 papers/entity/_entity_lexicon.json 扫描 papers/Markdown/*/index.md，
生成文献 ⟷ 实体名词对应关系：
- papers/entity/literature_entity_map.json   文献 stem -> 实体 id 列表
- papers/entity/entity_literature_map.json   实体 id -> 文献 stem 列表
- papers/entity/文献与实体对应关系.md       人类可读总表
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD_ROOT = ROOT / "Markdown"
ENTITY_DIR = ROOT / "entity"
LEXICON_PATH = ENTITY_DIR / "_entity_lexicon.json"


def load_lexicon() -> list[dict]:
    data = json.loads(LEXICON_PATH.read_text(encoding="utf-8"))
    compiled: list[dict] = []
    for row in data:
        patterns = [
            re.compile(p, re.IGNORECASE | re.DOTALL) for p in row["patterns"]
        ]
        compiled.append({**row, "_re": patterns})
    return compiled


def paper_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def mentions(text: str, lex_row: dict) -> bool:
    return any(r.search(text) for r in lex_row["_re"])


def main() -> None:
    if not LEXICON_PATH.is_file():
        raise SystemExit(f"缺少词典：{LEXICON_PATH}")

    lexicon = load_lexicon()
    lit_to_ent: dict[str, list[str]] = {}
    ent_to_lit: dict[str, list[str]] = defaultdict(list)

    stems: list[str] = []
    for d in sorted(MD_ROOT.iterdir()):
        if not d.is_dir():
            continue
        md = d / "index.md"
        if not md.is_file():
            continue
        stem = d.name
        stems.append(stem)
        txt = paper_text(md)
        hit_ids: list[str] = []
        for row in lexicon:
            if mentions(txt, row):
                eid = row["id"]
                hit_ids.append(eid)
                ent_to_lit[eid].append(stem)
        lit_to_ent[stem] = sorted(hit_ids)

    for eid in ent_to_lit:
        ent_to_lit[eid] = sorted(set(ent_to_lit[eid]))

    ENTITY_DIR.mkdir(parents=True, exist_ok=True)
    (ENTITY_DIR / "literature_entity_map.json").write_text(
        json.dumps(lit_to_ent, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (ENTITY_DIR / "entity_literature_map.json").write_text(
        json.dumps(dict(sorted(ent_to_lit.items())), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    id_to_label = {row["id"]: row.get("label_zh", row["id"]) for row in lexicon}

    lines: list[str] = [
        "# 文献与实体名词对应关系",
        "",
        "本文档由 `papers/scripts/build_literature_entity_map.py` 依据 `papers/entity/_entity_lexicon.json` 对 "
        "`papers/Markdown/*/index.md` 全文扫描自动生成；"
        "匹配规则为正则表达式（忽略大小写）。**未命中不代表文中未讨论相近概念**，可能仅为措辞或 OCR／转换差异。",
        "",
        "- 机器可读（按文献）：`papers/entity/literature_entity_map.json`",
        "- 机器可读（按实体）：`papers/entity/entity_literature_map.json`",
        "- 实体定义表：`papers/entity/文献实体名词索引.md`",
        "",
        f"覆盖文献数：**{len(stems)}**。实体词条数：**{len(lexicon)}**。",
        "",
        "---",
        "",
        "## 一、按文献列出所含实体",
        "",
    ]

    for stem in sorted(stems):
        ids = lit_to_ent.get(stem, [])
        lines.append(f"### `{stem}`")
        lines.append("")
        if not ids:
            lines.append("（未命中当前词典中的任一模式；请优先检查转换稿质量或扩充 `_entity_lexicon.json`。）")
        else:
            for eid in ids:
                lines.append(f"- **{id_to_label[eid]}**（`{eid}`）")
        lines.append("")

    lines.extend(
        [
            "---",
            "",
            "## 二、按实体列出相关文献",
            "",
        ]
    )

    for row in sorted(lexicon, key=lambda x: x["id"]):
        eid = row["id"]
        lbl = row.get("label_zh", eid)
        papers = ent_to_lit.get(eid, [])
        lines.append(f"### `{eid}` — {lbl}")
        lines.append("")
        if not papers:
            lines.append("（当前 Markdown 全集中未命中。）")
        else:
            for s in papers:
                lines.append(f"- `{s}`")
        lines.append("")

    out_md = ENTITY_DIR / "文献与实体对应关系.md"
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"已写入：literature_entity_map.json, entity_literature_map.json, {out_md.name}")


if __name__ == "__main__":
    main()
