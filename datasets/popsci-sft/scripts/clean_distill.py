#!/usr/bin/env python3
"""Clean raw distill conversations into SFT JSONL slices."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

META_PATTERNS = [
    re.compile(r"作为\s*AI[^。]*。"),
    re.compile(r"希望这有帮助[。.]?"),
    re.compile(r"好问题[！!]"),
]
ZH_LEN_MIN, ZH_LEN_MAX = 300, 1200
GROUNDED_MARKERS = ("【附带材料】", "【材料】")
BRIEF_MAX_CHARS = 400


def zh_len(s: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", s))


def strip_meta(text: str) -> str:
    for pat in META_PATTERNS:
        text = pat.sub("", text)
    return text.strip()


def infer_grounding(user_content: str, raw: dict) -> tuple[bool, str]:
    """Return (grounded, material_type)."""
    if any(m in user_content for m in GROUNDED_MARKERS):
        mat_len = 0
        for marker in GROUNDED_MARKERS:
            if marker in user_content:
                idx = user_content.index(marker)
                mat_len = max(mat_len, len(user_content) - idx)
                break
        if mat_len <= BRIEF_MAX_CHARS + 200:
            return True, "brief"
        return True, "full"
    if raw.get("grounded_material"):
        return True, "full"
    return False, "none"


def paper_ids_from_raw(raw: dict, user_content: str) -> list[str]:
    gm = raw.get("grounded_material") or ""
    for part in gm.replace("\\", "/").split("/"):
        if part.endswith(".json") or part.endswith(".txt"):
            stem = Path(part).stem
            if stem and stem not in ("sections", "claims", "entities"):
                return [stem]
    return []


def slice_conversation(
    raw: dict,
    domain: str = "quantum",
    schema_version: str = "1.2.0",
    material_version: str = "1",
) -> list[dict]:
    conv_id = raw.get("conversation_id", "unknown")
    teacher = raw.get("teacher_model", "unknown")
    messages = raw.get("messages", [])
    system_msg = next((m for m in messages if m.get("role") == "system"), None)

    samples: list[dict] = []
    seq = 0
    i = 0
    while i < len(messages):
        m = messages[i]
        if m.get("role") != "user":
            i += 1
            continue
        user_content = m.get("content", "")
        turn = []
        if system_msg:
            turn.append({"role": "system", "content": system_msg["content"]})
        turn.append({"role": "user", "content": user_content})
        if i + 1 < len(messages) and messages[i + 1].get("role") == "assistant":
            ast = strip_meta(messages[i + 1]["content"])
            if zh_len(ast) < 50:
                i += 2
                continue
            if zh_len(ast) > ZH_LEN_MAX:
                ast = ast[:ZH_LEN_MAX] + "……（已截断）"
            turn.append({"role": "assistant", "content": ast})
            grounded, material_type = infer_grounding(user_content, raw)
            paper_ids = paper_ids_from_raw(raw, user_content) if grounded else []
            seq += 1
            meta = {
                "conversation_id": conv_id,
                "teacher_model": teacher,
                "review_status": "draft",
                "lang": "zh",
                "schema_version": schema_version,
                "grounded": grounded,
                "material_type": material_type,
                "material_version": material_version,
            }
            if paper_ids:
                meta["paper_ids"] = paper_ids
            samples.append(
                {
                    "id": f"dist-{domain}-{conv_id}-{seq:03d}",
                    "source": "distill",
                    "domain": domain,
                    "task_type": "dialogue_distill",
                    "audience_level": raw.get("audience_level", "public"),
                    "split_group": conv_id,
                    "messages": turn,
                    "metadata": meta,
                }
            )
            i += 2
        else:
            i += 1
    return samples


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--domain", default="quantum")
    parser.add_argument("--material-version", default="1")
    args = parser.parse_args()

    all_samples: list[dict] = []
    for path in sorted(args.raw_dir.glob("*.json")):
        if path.name.startswith("."):
            continue
        raw = json.loads(path.read_text(encoding="utf-8"))
        all_samples.extend(
            slice_conversation(
                raw,
                domain=args.domain,
                material_version=args.material_version,
            )
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as f:
        for obj in all_samples:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    grounded_n = sum(1 for s in all_samples if s["metadata"].get("grounded"))
    print(
        f"wrote {len(all_samples)} slices ({grounded_n} grounded) -> {args.output}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
