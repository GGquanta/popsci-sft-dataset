# 轨 B 规模化采集流程（8 周 · 对齐计划书 v1.2.0）

**基准档：** 4,500–5,500 段 raw → 清洗后 **2.8 万–3.5 万条** 切片入候选池（经质检后并入 `processed/`）。  
**冲刺档：** 6,500–8,000 段 raw → **4.2 万–5.5 万条** 切片。

## 1. 周产出（基准档 · 全组合计）

| 周 | 累计 raw 段 | 累计清洗切片（候选） |
| --- | --- | --- |
| 1–2 | 约 600 | 约 2,000 |
| 3–4 | 约 2,200 | 约 8,000 |
| 5–6 | 约 4,500 | 约 20,000 |
| 7–8 | 约 5,500（封顶） | 约 28,000–35,000 |

**冲刺档：** 第 6 周后切片累计须 **≥35,000**；第 8 周轨 B `human_pass` **4.2 万–5.5 万**。

组内排班在第 2 周例会按实际人力折算；上表为**全组合计**，非 Git 仓库已提交行数。

## 2. 材料伴读与开放域

| 项 | 要求 |
| --- | --- |
| 材料伴读 | **≥45%**（user 含【附带材料】或【材料】+ 已交付 `materials/{stem}.txt`） |
| 开放域 | **≤30%**（`metadata.grounded=false`；冲刺档 ≤25%） |
| 知识点卡片 | 200–400 字提纲，`metadata.material_type=brief` |

材料包 SLA 见计划书 5.5 节；路径 `raw/distill/materials/{stem}.txt`。

## 3. 清洗流水线

```bash
python3 scripts/clean_distill.py \
  --raw-dir raw/distill/batch_20260520 \
  --output processed/distill_batch_20260520.jsonl \
  --domain quantum

python3 scripts/dedupe.py \
  --input processed/distill_batch_20260520.jsonl \
  --output processed/distill_batch_20260520.dedup.jsonl

python3 scripts/dedupe.py \
  --input processed/distill_batch_20260520.jsonl \
  --output processed/distill_batch_20260520.sim.dedup.jsonl \
  --similarity --threshold 0.92

python3 scripts/validate_schema.py processed/distill_batch_20260520.sim.dedup.jsonl
```

## 4. 人工抽检

- 全量对话 **20%** 抽检；
- 含数值、年份、人名、因果断言的轮次 **100%** 事实回溯；
- 第 7–8 周：复采拒答、边界与 `E_HALLUCINATION` → 轨 C。

## 5. Pilot 阶段

- 示范对话：`raw/distill/conv-pilot-*.json`（3 段）；
- 材料样例：`raw/distill/materials/2604.21791v1.txt`；
- 报告：`reports/pilot_track_b_report.md`。
