# Dashboard frontend / Dashboard 前端

[English](#english) · [简体中文](#简体中文)

## English

> Current source note (2026-09-06): the [signal correctness update](../../../docs/product/signal-quality-correctness.md) documents the new detector/topic versions, date-range behavior, offline review workflow, validation and pending deployment. Production remains the recorded V1.1 release.

FastAPI serves these dependency-free static assets:

| File | Responsibility |
|---|---|
| `index.html` | Semantic page structure |
| `styles.css` | Responsive visual system, states, and accessibility |
| `app.js` | `/api/v1` client, filtering, navigation, and rendering |

Loading this UI must remain read-only and must never trigger Apify
automatically.

---

## 简体中文

> 当前源码说明（2026-09-06）：[信号正确性更新](../../../docs/product/signal-quality-correctness.md)集中说明新版检测器／话题、日期范围、离线复核、验证和待部署事项。生产环境仍以已记录的 V1.1 发布为准。

这些无外部依赖的静态资源由 FastAPI 提供：

| 文件 | 职责 |
|---|---|
| `index.html` | 语义化页面结构 |
| `styles.css` | 响应式视觉系统、状态和无障碍支持 |
| `app.js` | `/api/v1` 客户端、筛选、导航和渲染 |

加载界面必须保持只读，绝不能自动触发 Apify。
