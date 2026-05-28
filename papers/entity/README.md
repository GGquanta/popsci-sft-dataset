# 文献实体名词（entity）

本目录存放从 **`papers/Markdown/`** 与 **`papers/summary/`** 相关文稿中归纳、并与主题对齐校验过的**实体名词**材料，便于检索、对齐翻译与后续知识图谱扩展。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `文献实体名词索引.md` | **主表**：按类别编排的实体释义（人工维护，与 `_entity_lexicon.json` 同步扩展）。 |
| `文献与实体对应关系.md` | **文献 ⟷ 实体**双向清单（自动生成）；运行 `papers/scripts/build_literature_entity_map.py` 更新。 |
| `literature_entity_map.json` | 文献文件夹名 `stem` → 实体 `id` 列表（JSON）。 |
| `entity_literature_map.json` | 实体 `id` → 文献 `stem` 列表（JSON）。 |
| `_entity_lexicon.json` | 实体词条、中文标签与用于扫描的正则模式；**人工维护**，扩表后需同步 `文献实体名词索引.md`。 |
| `_entity_candidates.tsv` | 机器抽取高频缩写候选（仅本地参考，默认忽略提交）。 |

## 维护命令

```bash
# 刷新「文献—实体」映射（依赖 Markdown 全文与 _entity_lexicon.json）
python3 papers/scripts/build_literature_entity_map.py

# （可选）刷新高频缩写候选表
python3 papers/scripts/extract_entity_candidates.py
```

## 维护约定

- 新增论文或大规模修订 Markdown 后，运行 `build_literature_entity_map.py` 更新对应关系；若引入新概念，请先在 `_entity_lexicon.json` 与 `文献实体名词索引.md` 中增补词条，再重跑映射脚本。
- 可重跑 `extract_entity_candidates.py` 获得高频缩写候选，**经人工筛选**后并入词典。
- 「实体」在本项目中主要指：**协议名、攻击与安全概念、器件与链路对象、度量指标、形式化工具（不等式、定理框架）、标准／接口名**等；一般不把普通作者姓氏单独列为实体，除非已成为固定称谓（如特定界限常以人名命名）。
