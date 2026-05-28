#!/usr/bin/env python3
"""Build registry.jsonl: paper_id / conversation_id -> sample_id lineage."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def registry_row(obj: dict) -> dict:
    meta = obj.get("metadata") or {}
    row: dict = {
        "sample_id": obj["id"],
        "source": obj.get("source"),
        "task_type": obj.get("task_type"),
        "review_status": meta.get("review_status"),
        "split_group": obj.get("split_group"),
    }
    paper_ids = meta.get("paper_ids")
    if paper_ids:
        row["paper_ids"] = paper_ids
    if meta.get("conversation_id"):
        row["conversation_id"] = meta["conversation_id"]
    if meta.get("pair_id"):
        row["pair_id"] = meta["pair_id"]
    if meta.get("source_sample_id"):
        row["source_sample_id"] = meta["source_sample_id"]
    if meta.get("grounded") is not None:
        row["grounded"] = meta["grounded"]
    return row


def collect(paths: list[Path]) -> list[dict]:
    rows: list[dict] = []
    seen_ids: set[str] = set()
    for path in paths:
        if not path.exists():
            print(f"skip missing: {path}", file=sys.stderr)
            continue
        with path.open(encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError as e:
                    print(f"{path}:{line_no} JSON error: {e}", file=sys.stderr)
                    continue
                sid = obj.get("id")
                if not sid:
                    print(f"{path}:{line_no} missing id", file=sys.stderr)
                    continue
                if sid in seen_ids:
                    print(f"warning: duplicate sample_id {sid} in {path}", file=sys.stderr)
                seen_ids.add(sid)
                rows.append(registry_row(obj))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Build popsci-sft registry.jsonl")
    parser.add_argument(
        "--input",
        nargs="+",
        type=Path,
        required=True,
        help="One or more JSONL files (globs expanded by shell)",
    )
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    rows = collect(args.input)
    if not rows:
        print("no samples found", file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"wrote {len(rows)} registry rows -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
