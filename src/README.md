# Application source / 应用源代码

[English](#english) · [简体中文](#简体中文)

## English

> Current source note (2026-09-06): the [signal correctness update](../docs/product/signal-quality-correctness.md) documents the new detector/topic versions, date-range behavior, offline review workflow, validation and pending deployment. Production remains the recorded V1.1 release.

This repository uses the standard Python `src` layout. The installable
`stockpulse` package lives in `src/stockpulse/`; keeping code here prevents
accidental imports from the repository root. See
[`stockpulse/README.md`](stockpulse/README.md) for the module map.

---

## 简体中文

> 当前源码说明（2026-09-06）：[信号正确性更新](../docs/product/signal-quality-correctness.md)集中说明新版检测器／话题、日期范围、离线复核、验证和待部署事项。生产环境仍以已记录的 V1.1 发布为准。

本仓库使用标准 Python `src` 布局。可安装的 `stockpulse` 包位于
`src/stockpulse/`，这样可以避免从仓库根目录意外导入未安装代码。模块地图
见 [`stockpulse/README.md`](stockpulse/README.md)。
