# `papers/` 目录说明

本目录聚合量子密钥分发（Quantum Key Distribution，QKD）相关 **PDF 本地归档**（若存在）、**全文 Markdown 转换稿**、**中文概括**、**实体名词与文献映射**、**文献互引三元组**及 **自动化脚本**。下文给出推荐阅读的目录结构与各路径职责。

---

## 目录结构（逻辑树）

```text
papers/
├── readme.md                          # 本说明
├── 量子密钥分发-*.md                   # 专题索引、文献综述等（见下文「根目录文档」）
│
├── Markdown/                           # 论文 PDF → Markdown 全文转换稿（按篇分子目录）
│   ├── README.md
│   └── <stem>/                         # 与 arXiv 版本号对应的文件夹名，如 2109.14600v2、quant-ph_0410075
│       ├── index.md                    # 正文主文件
│       └── assets/                     # 公式／插图导出的图片等资源（若有）
│
├── summary/                            # 与 Markdown 一一对应的中文两段式概括
│   ├── README.md
│   └── <stem>.md                       # 文件名 stem 与 Markdown 子目录名一致
│
├── entity/                             # 实体名词词典与「文献 ⟷ 实体」映射产物
│   ├── README.md
│   ├── 文献实体名词索引.md
│   ├── 文献与实体对应关系.md           # 脚本生成
│   ├── literature_entity_map.json
│   ├── entity_literature_map.json
│   └── _entity_lexicon.json            # 人工维护；可选 _entity_candidates.tsv（默认忽略提交）
│
├── relationship/                       # 集合内文献互引三元组（引用方；被引方；理由）
│   ├── README.md
│   ├── citation_triples.json
│   ├── _citation_rationale_details.json # 详细引用理由（人工维护键值）
│   └── 文献相互引用关系.md
│
├── scripts/                            # 转换、概括组装、实体扫描、互引生成等脚本
│   ├── pdf_to_markdown.py
│   ├── extract_for_summary.py
│   ├── emit_summaries.py
│   ├── summary_records_data.py
│   ├── build_literature_entity_map.py
│   ├── extract_entity_candidates.py
│   ├── analyze_markdown_citations.py
│   └── build_citation_triples.py
│
├── PDF/                                # 原始 PDF 归档（常被 .gitignore 忽略；本地克隆后可能有）
└── .venv-pdfmd/ 等                     # 本地 Python 虚拟环境（通常忽略提交）
```

当前仓库中 **`Markdown/` 下含全文转换稿的子目录共 48 个**，与 **`summary/` 下概括文件（除 `README.md`）数量一致**。

---

## 子目录职责概要

| 路径 | 职责 |
| --- | --- |
| `Markdown/` | 由 `scripts/pdf_to_markdown.py` 等从 PDF 生成的全文转换稿；公式与图表以 PDF 为准，详见该目录内 `README.md`。 |
| `summary/` | 每篇论文的中文摘要译文与全文概括，便于快速把握要点；生成流程见 `summary/README.md`。 |
| `entity/` | 实体名词主表、正则词典及文献—实体双向映射；维护命令见 `entity/README.md`。 |
| `relationship/` | 基于正文 arXiv 编号检测的集合内互引边及理由字段；更新命令见 `relationship/README.md`。 |
| `scripts/` | 自动化流水线：PDF→Markdown、摘要抽取与概括组装、实体映射、互引 JSON／Markdown 导出、互引分析辅助脚本。 |

---

## 根目录独立文档

与上述子目录并列、常用于检索与综述写作的 Markdown 文件（文件名以实际仓库为准）：

| 文件 | 用途（概要） |
| --- | --- |
| `量子密钥分发-arXiv-近期文献.md` | 按日期检索得到的 QKD 相关 arXiv 条目摘要索引。 |
| `量子密钥分发-arXiv-相关性排序文献.md` | 同一检索式下按「相关性」排序的条目说明与局限。 |
| `量子密钥分发-参考文献抽取八篇索引.md` | 从代表性正文参考文献中抽取的若干 arXiv 条目导读。 |
| `量子密钥分发-文献综述.md` | 基于 `summary/` 等资料撰写的文献综述。 |
| `量子密钥分发-文献综述（校订版）.md` | 综述校订稿（若存在）。 |

---

## 与版本管理相关的说明

- 仓库根目录 **`.gitignore`** 可能对 `papers/**/PDF`、`papers/summary/_extract_manifest.json` 等路径忽略提交；克隆后若缺少 PDF 或中间件，属正常现象。
- **`papers/scripts/__pycache__/`** 等为解释器缓存，一般无需入库。

---

## 维护命令速查

```bash
# 文献—实体映射
python3 papers/scripts/build_literature_entity_map.py

# 文献互引三元组
python3 papers/scripts/build_citation_triples.py

# （可选）集合内 arXiv 互引边列表（控制台输出）
python3 papers/scripts/analyze_markdown_citations.py
```

具体参数与依赖以各脚本头部说明及子目录 `README.md` 为准。
