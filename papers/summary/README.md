# 论文中文内容概括（summary）

本目录存放与 **`papers/Markdown/*/index.md`** 一一对应的中文说明文档，便于在不打开全文转换稿的情况下把握要点。

## 文档结构（每篇一致）

1. **一、摘要译文**：对英文摘要（或转换稿中与摘要相当的引言段落）的**中文译文**。若原文无独立 Abstract 段落，则依据首页提要性文字翻译。
2. **二、全文概括**：在通读转换稿结构基础上的**中文综述**，侧重问题背景、方法主线与结论；数学细节与公式以原文 PDF／Markdown 为准。

## 生成方式

- 抽取脚本：`papers/scripts/extract_for_summary.py`（生成 `_extract_manifest.json` 供校对，勿提交大体量中间件时可删除）。
- 组装脚本：`papers/scripts/emit_summaries.py`（读取 `summary_records_data.py` 中的 `RECORDS` 写入各 `.md`）。
- 数据文件：`papers/scripts/summary_records_data.py`（`RECORDS` 列表：每条含 `stem`、`abstract_zh`、`full_zh`）。

## 局限

- 概括依据为 **PDF→Markdown 自动转换稿**，若原文图表、参考文献或公式在转换中缺损，概括可能无法覆盖相应技术细节。
- 译文与综述为编辑性文本，**不作为学术引用依据**；正式引用请使用原始论文版本。
