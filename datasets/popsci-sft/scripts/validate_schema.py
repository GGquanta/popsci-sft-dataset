#!/usr/bin/env python3
"""Validate popsci-sft JSONL samples against sample.schema.json."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import jsonschema
except ImportError:
    jsonschema = None  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schema" / "sample.schema.json"

QUOTE_HASH_RE = re.compile(r"^[a-f0-9]{8}$")

FORCE_EVIDENCE_LITERATURE = {
    "extract_key_claims",
    "structured_summary",
    "term_glossary",
    "qa_grounded",
    "citation_hint",
    "noise_filter",
}

KEY_ASSERTION_LITERATURE = {
    "compare_methods",
    "multi_doc_merge",
    "outline_hierarchy",
}

REWRITE_LITERATURE = {"rewrite_popsci", "rewrite_student"}

ACCURACY_TASKS = {
    "hallucination_correct",
    "fact_verdict",
    "error_spotting",
    "contrastive_revision",
}

META_PHRASES = ("作为 AI", "作为人工智能", "希望这有帮助", "好问题")

GROUNDED_MARKERS = ("【附带材料】", "【材料】")


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def validate_quote_hashes(spans: list) -> list[str]:
    errors: list[str] = []
    for i, sp in enumerate(spans):
        qh = sp.get("quote_hash", "")
        if qh and not QUOTE_HASH_RE.match(qh):
            errors.append(
                f"evidence_spans[{i}].quote_hash must be 8 lowercase hex chars, got {qh!r}"
            )
    return errors


def user_has_material(messages: list) -> bool:
    for m in messages:
        if m.get("role") == "user":
            content = m.get("content", "")
            if any(marker in content for marker in GROUNDED_MARKERS):
                return True
    return False


def validate_business_rules(obj: dict) -> list[str]:
    errors: list[str] = []
    messages = obj.get("messages", [])
    roles = [m.get("role") for m in messages]
    if "assistant" not in roles:
        errors.append("messages must contain at least one assistant turn")

    meta = obj.get("metadata", {})
    status = meta.get("review_status")
    task = obj.get("task_type")
    source = obj.get("source")

    if status == "human_pass":
        for m in messages:
            if m.get("role") == "assistant":
                content = m.get("content", "")
                if len(content) < 20:
                    errors.append("assistant content too short for human_pass")
                for phrase in META_PHRASES:
                    if phrase in content:
                        errors.append(f"meta phrase detected: {phrase}")

    spans = meta.get("evidence_spans") or []
    errors.extend(validate_quote_hashes(spans))

    if source == "literature" and status == "human_pass":
        if task in FORCE_EVIDENCE_LITERATURE and not spans:
            errors.append(f"literature human_pass {task} missing evidence_spans")
        if task in KEY_ASSERTION_LITERATURE and not spans:
            errors.append(
                f"literature human_pass {task} missing evidence_spans (key assertion)"
            )
        if task in REWRITE_LITERATURE:
            assistant = next(
                (m.get("content", "") for m in messages if m.get("role") == "assistant"),
                "",
            )
            has_anchor = bool(spans)
            has_limit = "容易误解" in assistant or "局限" in assistant
            has_non_literal = "非材料字面" in assistant
            if not (has_anchor or has_limit or has_non_literal):
                errors.append(
                    "rewrite human_pass needs evidence_spans or 局限/容易误解/非材料字面"
                )

    if source == "distill" and task == "dialogue_distill" and status == "human_pass":
        grounded = meta.get("grounded")
        has_mat = user_has_material(messages)
        if grounded is None:
            errors.append("distill human_pass should set metadata.grounded")
        elif grounded and not has_mat:
            errors.append("grounded=true but user message lacks material markers")
        elif grounded is False and has_mat:
            errors.append("grounded=false but user message contains material markers")

    if not obj.get("split_group"):
        errors.append("split_group is recommended for train/val/test grouping")

    if source == "accuracy" and status == "human_pass":
        et = meta.get("error_types") or []
        if not et:
            errors.append("accuracy human_pass sample missing error_types")
        if task in ACCURACY_TASKS and not et:
            errors.append(f"accuracy task {task} requires error_types")

    return errors


def validate_file(path: Path, schema: dict, use_jsonschema: bool) -> tuple[int, int]:
    ok, fail = 0, 0
    validator = None
    if use_jsonschema and jsonschema is not None:
        validator = jsonschema.Draft202012Validator(schema)

    with path.open(encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"{path}:{i} JSON error: {e}", file=sys.stderr)
                fail += 1
                continue

            errs: list[str] = []
            if validator is not None:
                errs.extend(f"{e.message}" for e in validator.iter_errors(obj))
            errs.extend(validate_business_rules(obj))

            if errs:
                fail += 1
                print(f"{path}:{i} id={obj.get('id')}", file=sys.stderr)
                for e in errs:
                    print(f"  - {e}", file=sys.stderr)
            else:
                ok += 1
    return ok, fail


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate popsci-sft JSONL")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument(
        "--no-jsonschema",
        action="store_true",
        help="Skip jsonschema (business rules only)",
    )
    parser.add_argument(
        "--registry",
        type=Path,
        help="registry.jsonl: ensure every sample id appears exactly once",
    )
    args = parser.parse_args()

    schema = load_schema()
    use_js = not args.no_jsonschema
    if use_js and jsonschema is None:
        print(
            "warning: jsonschema not installed, using business rules only",
            file=sys.stderr,
        )
        use_js = False

    total_ok, total_fail = 0, 0
    all_ids: set[str] = set()
    dup_ids: set[str] = set()

    for p in args.paths:
        if not p.exists():
            print(f"missing: {p}", file=sys.stderr)
            total_fail += 1
            continue
        if p.suffix == ".jsonl":
            with p.open(encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        try:
                            sid = json.loads(line).get("id")
                            if sid:
                                if sid in all_ids:
                                    dup_ids.add(sid)
                                all_ids.add(sid)
                        except json.JSONDecodeError:
                            pass
        ok, fail = validate_file(p, schema, use_js)
        total_ok += ok
        total_fail += fail
        print(f"{p}: {ok} ok, {fail} failed")

    if dup_ids:
        print(f"warning: duplicate ids across inputs: {sorted(dup_ids)[:5]}...", file=sys.stderr)

    if args.registry and args.registry.exists():
        reg_ids = set()
        with args.registry.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    reg_ids.add(json.loads(line).get("sample_id"))
        missing = all_ids - reg_ids
        extra = reg_ids - all_ids
        if missing:
            print(f"registry missing {len(missing)} sample ids", file=sys.stderr)
            total_fail += 1
        if extra and args.paths:
            print(f"registry has {len(extra)} ids not in validated files", file=sys.stderr)

    return 1 if total_fail else 0


if __name__ == "__main__":
    sys.exit(main())
