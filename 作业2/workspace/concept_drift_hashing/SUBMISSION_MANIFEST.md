# 提交物清单

## 最终论文

- `output/pdf/生成的论文.pdf`：5 页学术论文，包含摘要、相关工作、方法、实验、图表、讨论、局限、结论和参考文献。
- `paper/paper.md`：论文可读源稿。
- `paper/references.bib`：参考文献记录。

## 生成过程与中间结果

- `ideas/idea_selection.md`：候选课题、选择理由和预注册假设。
- `literature/literature_review.md`：文献检索记录与研究缺口。
- `plans/experiment_plan.md`：数据、方法、指标与有效性边界。
- `data/experiment_config.json`：完整实验参数。
- `src/run_experiment.py`：数据流、LSH、ITQ、自适应策略、评估和画图代码。
- `src/build_paper.py`：论文源稿和 PDF 自动生成代码。
- `src/verify_outputs.py`：提交物和 PDF 完整性检查代码。
- `results/raw_results.csv`：全部 180 条方法-阶段-种子-码长结果。
- `results/summary_results.csv`：按阶段聚合的均值与标准差。
- `results/post_drift_comparison.csv`：漂移后主结果表。
- `results/*.png`：两张漂移曲线和一张精度-代价汇总图。
- `logs/agent_trace.jsonl`：Idea、文献、实验、分析和论文阶段的 Agent 轨迹。
- `logs/experiment_execution.log`：逐次实验执行日志。
- `logs/validation_report.json`：最终产物自动检查报告。

## 主结果

- 16 bit：自适应 ITQ 漂移后 mAP@50 为 0.961，静态 ITQ 为 0.773，提高 18.75 个百分点。
- 32 bit：自适应 ITQ 漂移后 mAP@50 为 0.979，静态 ITQ 为 0.916，提高 6.23 个百分点。
- 结论仅适用于受控合成特征流；论文明确说明未使用真实 CIFAR-100 数据。

## 复现命令

```powershell
python run_pipeline.py
```
