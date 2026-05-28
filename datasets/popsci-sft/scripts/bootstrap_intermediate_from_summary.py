#!/usr/bin/env python3
"""Bootstrap literature intermediate JSON from papers/summary/*.md (pilot scale-up)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SUMMARY_DIR = REPO / "papers" / "summary"
OUT_ROOT = Path(__file__).resolve().parents[1] / "raw" / "literature"


def parse_summary(md: str, stem: str) -> tuple[str, str]:
    abstract = ""
    body = ""
    if "## 一、摘要译文" in md:
        parts = md.split("## 一、摘要译文", 1)[1]
        if "## 二、" in parts:
            abstract, rest = parts.split("## 二、", 1)
            body = rest.split("\n", 1)[-1] if "\n" in rest else rest
        else:
            abstract = parts
    abstract = abstract.strip().strip("#").strip()
    body = body.strip()
    if not abstract:
        abstract = f"（待补充：{stem} 摘要）"
    if not body:
        body = abstract
    return abstract[:4000], body[:4000]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0, help="0 = all summaries")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    files = sorted(SUMMARY_DIR.glob("*.md"))
    files = [f for f in files if f.name != "README.md"]
    if args.limit:
        files = files[: args.limit]

    created = 0
    for path in files:
        stem = path.stem
        md = path.read_text(encoding="utf-8")
        abstract, body = parse_summary(md, stem)
        lit_dir = OUT_ROOT / stem
        if args.dry_run:
            print(f"would create {lit_dir}")
            continue
        lit_dir.mkdir(parents=True, exist_ok=True)

        sections = {
            "paper_stem": stem,
            "schema_version": "1.0.0",
            "sections": [
                {"section_id": "abstract", "title": "摘要", "para_id": "p1", "text": abstract},
                {"section_id": "body", "title": "全文概括", "para_id": "p2", "text": body},
            ],
        }
        (lit_dir / "sections.json").write_text(
            json.dumps(sections, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        h = hashlib.sha256(abstract.encode()).hexdigest()[:16]
        claim = {
            "claim_id": "c1",
            "text": abstract.split("。")[0] + "。" if "。" in abstract else abstract[:120],
            "evidence_spans": [
                {"doc": stem, "section": "abstract", "para_id": "p1", "quote_hash": f"sha256:{h}"}
            ],
        }
        (lit_dir / "claims.jsonl").write_text(
            json.dumps(claim, ensure_ascii=False) + "\n", encoding="utf-8"
        )

        entities = {
            "paper_stem": stem,
            "terms": [],
            "notes": "术语表待与 papers/entity 词典对齐后补充。",
        }
        (lit_dir / "entities.json").write_text(
            json.dumps(entities, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        (lit_dir / "figures_tables.json").write_text(
            json.dumps(
                {"paper_stem": stem, "figures": [], "tables": [], "notes": "试点骨架"},
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        created += 1

    print(f"bootstrapped {created} literature intermediate dirs under {OUT_ROOT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
