# Project configuration / 项目配置

[English](#english) · [简体中文](#简体中文)

## English

> Current source note (2026-09-06): the [signal correctness update](../docs/product/signal-quality-correctness.md) documents the new detector/topic versions, date-range behavior, offline review workflow, validation and pending deployment. Production remains the recorded V1.1 release.

This directory groups setup inputs that are safe to version. `env.example`
documents supported environment variables without real values, while
`requirements/` contains locked dependency sets for the base, AI, and
PostgreSQL runtimes. Real `.env` files and credentials stay untracked at the
repository root.

---

## 简体中文

> 当前源码说明（2026-09-06）：[信号正确性更新](../docs/product/signal-quality-correctness.md)集中说明新版检测器／话题、日期范围、离线复核、验证和待部署事项。生产环境仍以已记录的 V1.1 发布为准。

本目录集中保存可以安全纳入版本控制的配置输入。`env.example` 说明支持的
环境变量，但不包含真实值；`requirements/` 保存基础、AI 和 PostgreSQL 三组
锁定依赖。真实 `.env` 与凭证必须留在仓库根目录，并保持不受 Git 跟踪。
