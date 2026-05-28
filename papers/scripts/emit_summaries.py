#!/usr/bin/env python3
"""从 summary_records_data.py 中的 RECORDS 写入 papers/summary/<stem>.md。"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_pkg = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "summary_records_data", _pkg / "summary_records_data.py"
)
assert _spec and _spec.loader
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
RECORDS = _mod.RECORDS


def render(stem: str, md_rel: str, abstract_zh: str, full_zh: str) -> str:
    return (
        f"# {stem}｜中文内容概括\n\n"
        f"**对应全文：** `{md_rel}`\n\n"
        f"## 一、摘要译文\n\n"
        f"{abstract_zh.strip()}\n\n"
        f"## 二、全文概括\n\n"
        f"{full_zh.strip()}\n"
    )


def main() -> None:
    root = Path(__file__).resolve().parent.parent / "summary"
    root.mkdir(parents=True, exist_ok=True)
    for row in RECORDS:
        stem = row["stem"]
        md_rel = row.get("md_rel", f"papers/Markdown/{stem}/index.md")
        text = render(stem, md_rel, row["abstract_zh"], row["full_zh"])
        (root / f"{stem}.md").write_text(text, encoding="utf-8")
    print(f"已写入 {len(RECORDS)} 个文件 -> {root}")


if __name__ == "__main__":
    main()
