#!/usr/bin/env python3
"""Generate user prompts for track-C accuracy / hallucination correction tasks."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

TEMPLATES = {
    "hallucination_correct": (
        "下列【待审段落】在科普表述中存在事实或边界问题。请仅依据【材料】输出：\n"
        "1）修正后的段落；\n2）「错因」小节（1–3 条，对应具体句子）。\n\n"
        "【材料】\n{material}\n\n【待审段落】\n{before}"
    ),
    "fact_verdict": (
        "请仅根据【材料】对【主张】作出裁决：`支持` / `不支持` / `无法判断`，"
        "并引用材料中的依据句编号（如 p1、p2）。\n\n"
        "【材料】\n{material}\n\n【主张】\n{claim}"
    ),
    "error_spotting": (
        "请逐句检查【待审段落】，列出存在问题的句子，并标注类型："
        "编造数值、张冠李戴、过度概括、术语混淆、无依据因果、范围扩大化。"
        "无问题则输出「未发现材料外陈述」。\n\n"
        "【材料】\n{material}\n\n【待审段落】\n{before}"
    ),
    "contrastive_revision": (
        "基于【材料】，给出【劣化稿】的修订稿，并用不超过 5 条要点说明修订处。\n\n"
        "【材料】\n{material}\n\n【劣化稿】\n{before}"
    ),
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pairs", type=Path, required=True)
    parser.add_argument(
        "--task",
        choices=list(TEMPLATES.keys()),
        default="hallucination_correct",
    )
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    tpl = TEMPLATES[args.task]
    args.out.parent.mkdir(parents=True, exist_ok=True)

    with args.pairs.open(encoding="utf-8") as fin, args.out.open("w", encoding="utf-8") as fout:
        for line in fin:
            line = line.strip()
            if not line:
                continue
            pair = json.loads(line)
            material = pair.get("material", "")
            before = pair.get("before", "")
            claim = pair.get("claim") or before[:200]
            user_content = tpl.format(material=material, before=before, claim=claim)
            fout.write(
                json.dumps(
                    {
                        "pair_id": pair.get("pair_id"),
                        "task_type": args.task,
                        "user_content": user_content,
                        "error_types": pair.get("error_types", []),
                        "paper_ids": pair.get("paper_ids", []),
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
    print(f"wrote prompts -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
