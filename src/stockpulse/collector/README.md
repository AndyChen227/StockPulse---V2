# Collection adapters / 数据采集适配器

[English](#english) · [简体中文](#简体中文)

## English

> Current source note (2026-09-06): the [signal correctness update](../../../docs/product/signal-quality-correctness.md) documents the new detector/topic versions, date-range behavior, offline review workflow, validation and pending deployment. Production remains the recorded V1.1 release.

This boundary contains code that communicates with external data providers.
`apify_client.py` implements the cost-capped Stocktwits Actor interaction and
converts external output into the shared validation contract. Collection is a
paid side effect and must remain explicit, bounded, and non-retrying by
default.

---

## 简体中文

> 当前源码说明（2026-09-06）：[信号正确性更新](../../../docs/product/signal-quality-correctness.md)集中说明新版检测器／话题、日期范围、离线复核、验证和待部署事项。生产环境仍以已记录的 V1.1 发布为准。

本目录保存与外部数据提供商通信的代码。`apify_client.py` 实现带成本上限的
Stocktwits Actor 调用，并把外部输出交给共享校验契约。采集属于可能产生费用
的副作用，必须保持显式触发、有明确上限，并且默认不自动重试。
