#!/usr/bin/env python3
"""Split JSONL by split_group into train/val/test without group leakage."""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--train-ratio", type=float, default=0.9)
    parser.add_argument("--val-ratio", type=float, default=0.05)
    parser.add_argument("--group-key", default="split_group")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--exclude-groups-file",
        type=Path,
        help="JSONL/list of split_group values reserved for eval only",
    )
    args = parser.parse_args()

    exclude: set[str] = set()
    if args.exclude_groups_file and args.exclude_groups_file.exists():
        for line in args.exclude_groups_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                exclude.add(line)

    by_group: dict[str, list[dict]] = defaultdict(list)
    with args.input.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            g = obj.get(args.group_key) or obj.get("id", "unknown")
            by_group[g].append(obj)

    groups = sorted(by_group.keys())
    eval_groups = [g for g in groups if g in exclude]
    trainval_groups = [g for g in groups if g not in exclude]

    rng = random.Random(args.seed)
    rng.shuffle(trainval_groups)

    n = len(trainval_groups)
    n_val = max(1, int(n * args.val_ratio))
    n_test = max(1, int(n * (1 - args.train_ratio - args.val_ratio)))
    if n_val + n_test >= n:
        n_test = max(1, min(1, n - 1))
        n_val = max(1, min(1, n - n_test - 1))

    val_set = set(trainval_groups[:n_val])
    test_set = set(trainval_groups[n_val : n_val + n_test])
    train_set = set(trainval_groups[n_val + n_test :])

    splits = {"train": [], "val": [], "test": []}
    for g, items in by_group.items():
        if g in exclude:
            splits["test"].extend(items)
        elif g in val_set:
            splits["val"].extend(items)
        elif g in test_set:
            splits["test"].extend(items)
        else:
            splits["train"].extend(items)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in splits.items():
        out = args.out_dir / f"{name}.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for obj in rows:
                f.write(json.dumps(obj, ensure_ascii=False) + "\n")
        print(f"{name}: {len(rows)} samples ({out})")

    return 0


if __name__ == "__main__":
    sys.exit(main())
