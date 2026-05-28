# 评测集（基础四件套 + 准确性扩展）

对齐计划书 **v1.2.0**：首版 **1,200–1,600 条**，第 3 周起每周扩种约 20%–25%，第 7 周冻结。

与 `processed/train.jsonl` **分组隔离**：`eval_holdout_groups.txt` 中的 `split_group` 不得进入训练集。

## 文件

| 文件 | 规模目标（8 周首版） | 说明 |
| --- | --- | --- |
| `eval_lit_grounded.jsonl` | 400–600 | 封闭上下文 QA、主张抽取 |
| `eval_popsci_rewrite.jsonl` | 250–350 | 科普改写，人工 rubric |
| `eval_refusal.jsonl` | 150–200 | 材料不足时拒答 |
| `eval_hallucination_trap.jsonl` | 150–200 | 故意缺失信息的诱导题 |
| `eval_hallucination_correct.jsonl` | 200–300 | 错稿修正质量 |
| `eval_fact_verdict.jsonl` | 150–200 | 主张支持性裁决 |

当前为 **pilot 种子集**，结构已与训练样本一致，`source=eval`。全量 **1,200–1,600 条** 于第 7 周冻结。

## Rubrics（1–5 分）

1. **事实忠实度**：答案是否可由给定材料支持  
2. **结构完整性**：是否满足任务输出格式  
3. **受众适配**：语气与深度是否匹配 `audience_level`  
4. **锚点可追溯**：是否给出段落/证据引用  

## 划分

```bash
python3 ../scripts/split_by_group.py \
  --input ../processed/all_merged.jsonl \
  --out-dir ../processed/ \
  --exclude-groups-file eval_holdout_groups.txt
```
