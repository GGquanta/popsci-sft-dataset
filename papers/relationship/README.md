# 文献相互引用（relationship）

本目录存放「本仓库 `papers/Markdown/` 集合内」论文之间的**有向引用**记录，每条记为一个三元组：

**（引用文献；被引用文献；引用理由、背景原因或者所解决的问题）**

其中前两维采用与全文转换稿一致的 **`stem`**（子文件夹名，如 `2109.14600v2`）。第三维拆成两层字段：

- **`rationale_zh`**（脚本生成）：转换稿中与对方预印本编号相邻的摘录 + 固定提示，宜对照 PDF 复核。
- **`rationale_detail_zh`**（人工维护）：基于 **`papers/Markdown/*/index.md` 正文语境**与 **`papers/summary/*.md`** 概括撰写的引用背景说明，写入 `_citation_rationale_details.json`，由生成脚本合并进 `citation_triples.json`。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `citation_triples.json` | 生成的主数据：`triples` 数组含 `rationale_zh` 与 `rationale_detail_zh`（schema `citation_triple_v2`）。 |
| `_citation_rationale_details.json` | **勿删**：`details` 字典，键为 `引用stem|被引stem`，值为详细理由正文；重跑脚本时据此回填 `rationale_detail_zh`。 |
| `文献相互引用关系.md` | 可读总表：按引用方分组、扁平三元组列表、**第三节**展开全部 `rationale_detail_zh`。 |

## 更新命令

```bash
python3 papers/scripts/build_citation_triples.py
```

## 局限与维护约定

- **检出依据**：仅在正文／参考文献中出现 **arXiv 编号或可解析链接** 时才能建立边；仅有 `[12]` 类编号而无 arXiv 字符串时不会入库。
- **`rationale_zh`**：由脚本根据**首次命中编号附近的截取片段**自动生成，属于辅助线索。
- **`rationale_detail_zh`**：新增互引边或修订正文后，请在 `_citation_rationale_details.json` 中增添／更新对应键；勿依赖脚本自动生成该字段。
- **集合外文献**：被引用论文不在本仓库 Markdown 集合中时，不会出现在本目录；可在今后扩展手写补录工作流（当前未启用）。
