# popsci-sft — 科普小模型监督微调数据集

面向 7B–14B 参数模型的 STEM 科普场景 SFT 数据，侧重知识提取、结构化整理与信息提炼。完整构建规范见 [`tech-plans/科普模型训练数据集构建计划.md`](../../tech-plans/科普模型训练数据集构建计划.md)（**v1.2.0**）。

## 交付档位（8 周首版）

| 档位 | `human_pass` 合计 | 轨 A | 轨 B | 轨 C |
| --- | --- | --- | --- | --- |
| **基准档**（默认验收） | **4.5 万–5.5 万条** | 0.5 万–0.7 万 | 2.8 万–3.5 万 | 0.8 万–1.2 万 |
| **冲刺档** | **6 万–8 万条** | 同左 | 4.2 万–5.5 万 | 同左 |

轨 A 规模由 **180–200 篇 × 每篇 25–35 条** 闭合；文献池当前为量子域试点（48 篇），能源/信息域待扩。第 2 周例会选定档位与人力，见计划书 1.5 节。

## 数据轨

| 轨 | `source` | 说明 |
| --- | --- | --- |
| A | `literature` | 文献中间层 → 封闭上下文指令 |
| B | `distill` | API 教师对话蒸馏（材料伴读 ≥45%，开放域 ≤30%） |
| C | `accuracy` | 幻觉修正、事实裁决、错句标注 |

## 快速开始

```bash
cd datasets/popsci-sft

# 校验样本格式与业务规则
python3 scripts/validate_schema.py processed/pilot_track_a.jsonl

# 由 processed 合并文件生成血缘 registry
python3 scripts/build_registry.py \
  --input processed/pilot_track_*.jsonl processed/all_merged.jsonl \
  --out processed/registry.jsonl

# 清洗蒸馏对话 → 切片（自动标注 grounded / material_type）
python3 scripts/clean_distill.py \
  --raw-dir raw/distill \
  --output processed/distill_slices.jsonl

# 划分 train/val/test（eval 组隔离）
python3 scripts/split_by_group.py \
  --input processed/all_merged.jsonl \
  --out-dir processed/ \
  --exclude-groups-file eval/eval_holdout_groups.txt

# 去重（精确或 3-gram Jaccard ≥0.92）
python3 scripts/dedupe.py --input processed/train.jsonl --output processed/train.dedup.jsonl
python3 scripts/dedupe.py --input processed/train.jsonl --output processed/train.sim.dedup.jsonl \
  --similarity --threshold 0.92
```

## 目录

| 路径 | 说明 |
| --- | --- |
| `schema/` | JSON Schema 与 Dataset Card |
| `raw/` | manifest、Prompt 库、中间层、蒸馏 raw、`distill/materials/` |
| `raw/accuracy/` | 轨 C 劣化对 `pairs.jsonl` |
| `processed/` | 质检通过样本与 `registry.jsonl` |
| `eval/` | 评测集（与 train 分组隔离） |
| `scripts/` | 校验、划分、去重、registry、导出 |
| `docs/` | 轨 B/C 规模化说明 |
| `reports/` | 质检与周报 |

## 版本

- 计划书：**v1.2.0**
- Schema：**1.2.0**（含 `grounded`、`material_type`、`material_version`）
- 试点：`pilot`（轨 A/B/C 样例 + eval 种子；仓库行数 ≠ 全组 KPI）

## 许可与声明

- 文献文本遵守各论文原始许可；公开集以摘要、改写与短引为主。
- 数据集用于辅助科普与信息提炼，不替代同行评议与学术判断。
