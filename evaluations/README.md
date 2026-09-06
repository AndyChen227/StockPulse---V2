# Sentiment evaluations / 情绪评估

[English](#english) · [简体中文](#简体中文)

## English

> Current source note (2026-09-06): the [signal correctness update](../docs/product/signal-quality-correctness.md) documents the new detector/topic versions, date-range behavior, offline review workflow, validation and pending deployment. Production remains the recorded V1.1 release.

This directory contains reproducible, non-private sentiment evaluation
artifacts. `finance_sentiment_v1.jsonl` is the published 36-example baseline.
`finance_sentiment_v2.jsonl` contains 150 balanced examples with `topic`,
`challenge`, `difficulty`, and `split` metadata. `results/` stores
machine-readable model outputs. Do not edit a published dataset in
place—create a new version and document it in
[`docs/analysis/sentiment-evaluation.md`](../docs/analysis/sentiment-evaluation.md).

---

## 简体中文

> 当前源码说明（2026-09-06）：[信号正确性更新](../docs/product/signal-quality-correctness.md)集中说明新版检测器／话题、日期范围、离线复核、验证和待部署事项。生产环境仍以已记录的 V1.1 发布为准。

本目录保存可复现且不含私人数据的情绪评估文件。
`finance_sentiment_v1.jsonl` 是已发布的 36 条基线。
`finance_sentiment_v2.jsonl` 包含 150 条平衡样例，并增加 `topic`、
`challenge`、`difficulty` 和 `split` 元数据。`results/` 保存机器可读结果。
已发布的数据集不得原地修改；应创建新版本，并在
[`docs/analysis/sentiment-evaluation.md`](../docs/analysis/sentiment-evaluation.md)
中记录。
