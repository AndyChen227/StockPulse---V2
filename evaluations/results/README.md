# Evaluation results / 评估结果

[English](#english) · [简体中文](#简体中文)

## English

Each JSON file records one reproducible model evaluation, including dataset
identity, configuration, metrics, and individual errors. Filenames identify
the candidate model and evaluation version. Regenerate results through the
evaluation runner rather than hand-editing metrics.

V2 development reports use the `-v2-development.json` suffix. They cover only
the 105-example development split; absence of a held-out result is intentional
until model and policy choices are frozen.

---

## 简体中文

每个 JSON 文件记录一次可复现的模型评估，包括数据集身份、配置、指标和逐项
错误。文件名用于标识候选模型与评估版本。应通过评估运行器重新生成结果，
不要手工修改指标。

V2 开发集报告使用 `-v2-development.json` 后缀，仅覆盖 105 条开发样例。在模型
和规则选择冻结前，不生成保留集结果是有意的安排。
