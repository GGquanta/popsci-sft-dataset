#!/usr/bin/env python3
"""
扫描 papers/Markdown/*/index.md 中对 arXiv 编号的提及，构建「集合内」文献互引三元组：

（引用文献 stem；被引用文献 stem；理由——含转换稿语境摘录说明）

输出：
  papers/relationship/citation_triples.json
  papers/relationship/文献相互引用关系.md

详细引用理由（rationale_detail_zh）来自人工维护的
  papers/relationship/_citation_rationale_details.json（details 字典，键为 citing_stem|cited_stem）。
若键缺失，对应字段为空字符串，脚本运行时会打印提示。
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

# 与 analyze_markdown_citations 保持一致，并补充 quant-ph_XXXXXXX 文件夹规范
RE_NEW = re.compile(
    r"(?:arXiv|arxiv)\s*:\s*(\d{4}\.\d{4,5})"
    r"|arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})"
    r"|\b(\d{4}\.\d{4,5})v?\d*\b"
)
RE_OLD = re.compile(
    r"(?:arXiv|arxiv)\s*:\s*(quant-ph/\d{7})"
    r"|arxiv\.org/(?:abs|pdf)/(quant-ph/\d{7})"
    r"|(?:^|\s)(quant-ph/\d{7})v?\d*\b"
)


def stem_to_canonical(stem: str) -> str:
    """目录名 -> 逻辑上的 arXiv 规范串（用于互判是否为同一篇仓库内论文）。"""
    m = re.match(r"^quant-ph_(\d{7})$", stem, re.I)
    if m:
        return f"quant-ph/{m.group(1)}"
    m = re.match(r"^(\d{4}\.\d{4,5})v\d+", stem)
    if m:
        return m.group(1)
    m = re.match(r"^(\d{7})v\d+", stem)
    if m:
        return f"quant-ph/{m.group(1)}"
    m = re.match(r"^(quant-ph/\d{7})$", stem, re.I)
    if m:
        return m.group(1).lower()
    return stem


def text_to_canonical_ids(text: str) -> set[str]:
    found: set[str] = set()
    for a, b, c in RE_NEW.findall(text):
        vid = a or b or c
        if vid:
            found.add(vid)
    for a, b, c in RE_OLD.findall(text):
        oid = (a or b or c).lower()
        if oid:
            found.add(oid)
    return found


def cited_id_search_patterns(canonical: str) -> list[str]:
    """在正文中定位被引用编号时使用的候选子串（优先长的）。"""
    if canonical.startswith("quant-ph/"):
        num = canonical.split("/", 1)[1]
        return [
            f"quant-ph/{num}",
            f"arxiv.org/abs/quant-ph/{num}",
            f"arXiv:quant-ph/{num}",
            f"arxiv:quant-ph/{num}",
            num,
        ]
    return [canonical, f"arXiv:{canonical}", f"arxiv:{canonical}", f"arxiv.org/abs/{canonical}"]


def extract_snippet(text: str, canonical: str, window: int = 160) -> str:
    lowered = text.lower()
    best_idx: int | None = None
    for pat in cited_id_search_patterns(canonical):
        idx = lowered.find(pat.lower())
        if idx >= 0 and (best_idx is None or idx < best_idx):
            best_idx = idx
    if best_idx is None:
        return ""
    start = max(0, best_idx - window // 2)
    end = min(len(text), best_idx + len(canonical) + window // 2)
    frag = text[start:end]
    frag = re.sub(r"\s+", " ", frag).strip()
    if start > 0:
        frag = "…" + frag
    if end < len(text):
        frag = frag + "…"
    return frag[:500]


def discover_papers(markdown_root: Path) -> tuple[dict[str, str], dict[str, Path]]:
    """canonical_id -> stem；stem -> index.md 路径"""
    canonical_to_stem: dict[str, str] = {}
    stem_to_md: dict[str, Path] = {}
    for d in sorted(markdown_root.iterdir()):
        if not d.is_dir():
            continue
        md = d / "index.md"
        if not md.is_file():
            continue
        stem = d.name
        cid = stem_to_canonical(stem)
        if cid in canonical_to_stem and canonical_to_stem[cid] != stem:
            raise SystemExit(f"规范编号冲突：{cid} 对应 {canonical_to_stem[cid]} 与 {stem}")
        canonical_to_stem[cid] = stem
        stem_to_md[stem] = md
    return canonical_to_stem, stem_to_md


def load_rationale_detail_overlay(rel_dir: Path) -> dict[str, str]:
    overlay = rel_dir / "_citation_rationale_details.json"
    if not overlay.is_file():
        return {}
    data = json.loads(overlay.read_text(encoding="utf-8"))
    raw = data.get("details")
    return raw if isinstance(raw, dict) else {}


def build_triples(
    canonical_to_stem: dict[str, str],
    stem_to_md: dict[str, Path],
    rationale_detail_by_edge: dict[str, str],
) -> list[dict[str, str]]:
    triples: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    for src_cid, citing_stem in sorted(canonical_to_stem.items(), key=lambda x: x[1]):
        body = stem_to_md[citing_stem].read_text(encoding="utf-8", errors="replace")
        cited_set = text_to_canonical_ids(body)
        for tgt_cid in sorted(cited_set):
            if tgt_cid == src_cid:
                continue
            if tgt_cid not in canonical_to_stem:
                continue
            cited_stem = canonical_to_stem[tgt_cid]
            key = (citing_stem, cited_stem)
            if key in seen:
                continue
            seen.add(key)

            snippet = extract_snippet(body, tgt_cid)
            if snippet:
                rationale = (
                    "引用方全文转换稿中出现被引用文献的预印本编号；下列摘录邻近语境供判断引用背景（正式引用动机请以 PDF 原文为准）："
                    + snippet
                )
            else:
                rationale = (
                    "检测到集合内 arXiv 编号互引，但转换稿中未能截取连贯语境片段；请打开引用方 PDF／Markdown 检索编号并手写补充理由。"
                )

            edge_key = f"{citing_stem}|{cited_stem}"
            detail = rationale_detail_by_edge.get(edge_key, "")
            if isinstance(detail, str):
                detail_zh = detail
            else:
                detail_zh = ""

            triples.append(
                {
                    "citing_stem": citing_stem,
                    "cited_stem": cited_stem,
                    "rationale_zh": rationale,
                    "rationale_detail_zh": detail_zh,
                    "cited_canonical_id": tgt_cid,
                    "detection": "markdown_arxiv_token",
                }
            )

    triples.sort(key=lambda r: (r["citing_stem"], r["cited_stem"]))
    return triples


def write_markdown(out_md: Path, payload: dict[str, object]) -> None:
    triples = payload["triples"]
    assert isinstance(triples, list)
    lines: list[str] = [
        "# 文献相互引用关系（三元组）",
        "",
        "每条记录对应一个三元组：**（引用文献；被引用文献；引用理由、背景或所解决的问题）**。",
        "",
        "- **引用文献**、**被引用文献**：取 `papers/Markdown/` 下子文件夹名（`stem`），与全文转换稿一一对应。",
        "- **理由（rationale_zh）**：脚本依据转换稿中与对方编号相邻的片段自动生成，宜对照 PDF 复核。",
        "- **详细理由（rationale_detail_zh）**：人工阅读全文转换稿与摘要概括后撰写，见第三节；数据源为 `_citation_rationale_details.json`。",
        "- **范围**：仅收录「引用方与被引用方均在本仓库 Markdown 集合中」的边；正文仅有 `[12]` 类数字而无 arXiv 字符串时无法自动检出。",
        "",
        f"生成日期：{payload.get('generated_at', '')}；自动检出边数：**{len(triples)}**。",
        "",
        "---",
        "",
        "## 一、按引用方分组",
        "",
    ]

    by_citing: dict[str, list[dict[str, str]]] = {}
    for t in triples:
        assert isinstance(t, dict)
        by_citing.setdefault(t["citing_stem"], []).append(t)

    for citing in sorted(by_citing.keys()):
        lines.append(f"### {citing}")
        lines.append("")
        lines.append("| 被引用文献 | 理由（含语境摘录） |")
        lines.append("| --- | --- |")
        for t in by_citing[citing]:
            cited = t["cited_stem"]
            rat = str(t["rationale_zh"]).replace("|", "\\|")
            lines.append(f"| {cited} | {rat} |")
        lines.append("")

    lines.extend(
        [
            "---",
            "",
            "## 二、扁平三元组列表",
            "",
        ]
    )
    for i, t in enumerate(triples, 1):
        assert isinstance(t, dict)
        lines.append(f"{i}. （**{t['citing_stem']}**；**{t['cited_stem']}**；{t['rationale_zh']}）")
        lines.append("")

    lines.extend(
        [
            "---",
            "",
            "## 三、引用理由详解（rationale_detail_zh）",
            "",
            "以下为基于 **`papers/Markdown/*/index.md` 正文语境** 与 **`papers/summary/*.md` 摘要概括** 归纳的引用背景说明；数学细节与定理表述仍以 PDF 为准。",
            "",
        ]
    )
    for t in triples:
        assert isinstance(t, dict)
        d = str(t.get("rationale_detail_zh", "")).strip()
        lines.append(f"### {t['citing_stem']} → {t['cited_stem']}")
        lines.append("")
        hint = (
            f"（尚未撰写：请在 `_citation_rationale_details.json` 的 `details` 中增加键 "
            f"`{t['citing_stem']}|{t['cited_stem']}`。）"
        )
        lines.append(d if d else hint)
        lines.append("")

    out_md.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    markdown_root = root / "Markdown"
    rel_dir = root / "relationship"
    if not markdown_root.is_dir():
        print(f"未找到目录: {markdown_root}")
        return
    rel_dir.mkdir(parents=True, exist_ok=True)

    canonical_to_stem, stem_to_md = discover_papers(markdown_root)
    rationale_overlay = load_rationale_detail_overlay(rel_dir)
    triples = build_triples(canonical_to_stem, stem_to_md, rationale_overlay)

    missing_detail = [
        f"{t['citing_stem']}|{t['cited_stem']}"
        for t in triples
        if not str(t.get("rationale_detail_zh", "")).strip()
    ]
    if missing_detail:
        print("警告：以下边缺少 rationale_detail_zh，请在 _citation_rationale_details.json 补全：")
        for k in missing_detail:
            print(f"  - {k}")

    payload = {
        "generated_at": date.today().isoformat(),
        "schema": "citation_triple_v2",
        "description_zh": "引用文献 stem、被引用文献 stem、自动摘录理由 rationale_zh、人工详解 rationale_detail_zh",
        "triples": triples,
    }

    out_json = rel_dir / "citation_triples.json"
    out_md = rel_dir / "文献相互引用关系.md"
    out_json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    write_markdown(out_md, payload)
    print(f"已写入：{out_json.relative_to(root.parent)}（{len(triples)} 条）")
    print(f"已写入：{out_md.relative_to(root.parent)}")


if __name__ == "__main__":
    main()
