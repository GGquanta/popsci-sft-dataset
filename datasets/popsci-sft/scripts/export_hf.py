#!/usr/bin/env python3
"""Export JSONL to Hugging Face datasets on disk."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()

    try:
        from datasets import Dataset
    except ImportError:
        print("install: pip install datasets", file=sys.stderr)
        return 1

    rows = []
    with args.input.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))

    ds = Dataset.from_list(rows)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    ds.save_to_disk(str(args.out_dir))
    print(f"saved {len(rows)} rows to {args.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
