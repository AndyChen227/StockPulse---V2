# Architecture documents / 架构文档

[English](#english) · [简体中文](#简体中文)

## English

> Current source note (2026-09-06): the [signal correctness update](../product/signal-quality-correctness.md) documents the new detector/topic versions, date-range behavior, offline review workflow, validation and pending deployment. Production remains the recorded V1.1 release.

This folder explains how the application is built and how runtime boundaries
interact.

| File | Boundary it explains |
|---|---|
| [`api.md`](api.md) | FastAPI read endpoints, errors, pagination, and guarded actions |
| [`postgresql.md`](postgresql.md) | Production persistence, pooling, migrations, backup, and recovery |
| [`cloud-run.md`](cloud-run.md) | Dashboard service and pipeline Job container/runtime contracts |

---

## 简体中文

> 当前源码说明（2026-09-06）：[信号正确性更新](../product/signal-quality-correctness.md)集中说明新版检测器／话题、日期范围、离线复核、验证和待部署事项。生产环境仍以已记录的 V1.1 发布为准。

本目录说明应用如何构建，以及各运行边界如何协作。

| 文件 | 说明的边界 |
|---|---|
| [`api.md`](api.md) | FastAPI 只读接口、错误、分页和受保护操作 |
| [`postgresql.md`](postgresql.md) | 生产持久化、连接池、迁移、备份与恢复 |
| [`cloud-run.md`](cloud-run.md) | Dashboard 服务与流水线 Job 的容器和运行契约 |
