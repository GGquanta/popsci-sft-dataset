# 轨 B 试点报告（Pilot）

**版本：** pilot-2026-05（计划书 v1.2.0）  
**状态：** 流程验证完成，待规模化采集  

## 1. 目标与完成情况

| 项 | 目标 | 实际 |
| --- | --- | --- |
| Prompt 库 v1 | ≥ 40 条 | 42 条（`raw/prompt_bank_v1.jsonl`） |
| 原始对话 pilot | 200 段 | 3 段示范（`raw/distill/conv-pilot-*.json`） |
| 清洗脚本 | v1 可用 | `scripts/clean_distill.py` |
| 清洗后样本 | 验证切片逻辑 | 4 条（`processed/pilot_track_b.jsonl`）；`clean_distill.py` 写入 `grounded` / `material_type` |
| 材料包样例 | `raw/distill/materials/{stem}.txt` | `2604.21791v1.txt` |

说明：200 段 raw 对话由蒸馏组在试点周按 [`docs/track_b_scale.md`](../docs/track_b_scale.md) 继续补齐；本仓库提交的是**可复现流程与样例**，避免包含 API 密钥或未脱敏日志。

## 2. 清洗规则验证

| 规则 | 结果 |
| --- | --- |
| 去除元话语 | 通过 |
| assistant 长度截断 | 通过 |
| 多轮切片为单轮样本 | 通过（conv-pilot-001 → 2 条） |
| schema 校验 | `validate_schema.py` 0 failed |

## 3. 轨 A 融合样例

`conv-pilot-002` 使用 `2604.21791v1` 中间层材料作为 user 上下文，验证「带着材料聊科普」路径。

## 4. 后续行动

1. 蒸馏组按 Prompt 库批量采集至 200 段 raw；
2. 质检组抽检 20% 并更新 `review_status`；
3. 数据负责人合并入 `all_merged.jsonl` 并重新划分。
