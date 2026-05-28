#!/usr/bin/env python3
"""Deduplicate popsci-sft JSONL by id or assistant text (exact or 3-gram Jaccard)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from text_utils import char_ngrams, jaccard_similarity, normalize_for_hash


def normalize(text: str) -> str:
    return re.sub(r"\s+", "", text.lower())


def fingerprint(obj: dict) -> str:
    parts: list[str] = []
    for m in obj.get("messages", []):
        if m.get("role") == "assistant":
            parts.append(normalize(m.get("content", "")))
    key = obj.get("id", "") + "|" + "|".join(parts)
    return hashlib.sha256(key.encode()).hexdigest()


def assistant_text(obj: dict) -> str:
    return "\n".join(
        m.get("content", "")
        for m in obj.get("messages", [])
        if m.get("role") == "assistant"
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--key",
        choices=["id", "content"],
        default="content",
        help="Dedupe key: id or assistant content hash",
    )
    parser.add_argument(
        "--similarity",
        action="store_true",
        help="Use character 3-gram Jaccard similarity (within same conversation_id)",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.92,
        help="Drop if Jaccard >= threshold (with --similarity)",
    )
    parser.add_argument(
        "--group-key",
        default="split_group",
        help="Only compare samples sharing this field when using --similarity",
    )
    args = parser.parse_args()

    rows: list[dict] = []
    with args.input.open(encoding="utf-8") as fin:
        for line in fin:
            line = line.strip()
            if line:
                rows.append(json.loads(line))

    kept: list[dict] = []
    dropped = 0

    if args.similarity:
        buckets: dict[str, list[tuple[set[str], dict]]] = {}
        for obj in rows:
            g = obj.get(args.group_key) or obj.get("id", "unknown")
            text = normalize_for_hash(assistant_text(obj))
            shingles = char_ngrams(text, 3)
            bucket = buckets.setdefault(g, [])
            duplicate = False
            for prev_shingles, _ in bucket:
                if jaccard_similarity(shingles, prev_shingles) >= args.threshold:
                    duplicate = True
                    break
            if duplicate:
                dropped += 1
                continue
            bucket.append((shingles, obj))
            kept.append(obj)
    else:
        seen: set[str] = set()
        for obj in rows:
            if args.key == "id":
                k = obj.get("id", "")
            else:
                k = fingerprint(obj)
            if k in seen:
                dropped += 1
                continue
            seen.add(k)
            kept.append(obj)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as fout:
        for obj in kept:
            fout.write(json.dumps(obj, ensure_ascii=False) + "\n")

    print(f"kept={len(kept)} dropped={dropped} -> {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
