# 轨 C：幻觉修正与准确性审查 — 规模化说明（v1.2.0）

**目标（全组合计）：** **8,000–12,000 条** `human_pass`，`source=accuracy`。其中 **≥30%** 来自轨 A/B 质检移交的真实修订对；劣化合成 **≤50%**。

## 1. 周产出（基准档 · 全组合计）

| 周 | 累计 `human_pass` |
| --- | --- |
| 1–2 | 约 800（试点 + 规范冻结） |
| 3–4 | 约 2,000 |
| 5–6 | 约 6,000 |
| 7–8 | 约 8,000–12,000（冻结） |

第 3–8 周轨 C 执行计划书 **7.5 节**：**100% 双审**（与轨 A/B 随机抽检并行）。

## 2. 每日流水线

1. 领取 `raw/accuracy/{batch_id}/pairs.jsonl` 或质检池 `E_HALLUCINATION` 样本；
2. 标注 `assistant`；
3. 复核员独立验证 → 一致后 `human_pass`；
4. `validate_schema.py` 通过；
5. 周五合并入 `processed/` 并运行 `build_registry.py`。

## 3. 劣化规则（造错清单）

| error_types | 造错手法 |
| --- | --- |
| `fabricated_number` | 添加材料中不存在的距离、速率、年份 |
| `misattributed_claim` | 把 A 论文结论安到 B 协议 |
| `overgeneralization` | 删除「在……假设下」限定语 |
| `term_confusion` | 混淆近义术语 |
| `false_causality` | 添加无依据因果 |
| `scope_overflow` | 将实验室结论写成产业现状 |

试点对：`raw/accuracy/batch_pilot/pairs.jsonl`。

## 4. 与轨 A/B 协作

- 轨 A 每周向共享池提交可劣化 pass 摘要/改写（条数由例会约定）；
- 轨 B 移交材料不足却胡答片段；
- 质检组轨 C **100% 双审**。

## 5. 命令

```bash
python3 scripts/generate_accuracy_prompts.py \
  --pairs raw/accuracy/batch_pilot/pairs.jsonl \
  --task hallucination_correct \
  --out raw/accuracy/batch_pilot/prompts.jsonl

python3 scripts/validate_schema.py processed/pilot_track_c.jsonl
```
