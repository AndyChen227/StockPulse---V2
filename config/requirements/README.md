# Dependency sets / 依赖集合

[English](#english) · [简体中文](#简体中文)

## English

> Current source note (2026-09-06): the [signal correctness update](../../docs/product/signal-quality-correctness.md) documents the new detector/topic versions, date-range behavior, offline review workflow, validation and pending deployment. Production remains the recorded V1.1 release.

| File | Runtime it installs |
|---|---|
| `base.txt` | Lightweight collection, API, Dashboard, and SQLite runtime |
| `ai.txt` | Base runtime plus pinned PyTorch and Transformers |
| `postgres.txt` | Base runtime plus the PostgreSQL driver and connection pool |

Install from the repository root, for example:

```powershell
python -m pip install -r config/requirements/postgres.txt
```

Keep every pin synchronized with `pyproject.toml`.

---

## 简体中文

> 当前源码说明（2026-09-06）：[信号正确性更新](../../docs/product/signal-quality-correctness.md)集中说明新版检测器／话题、日期范围、离线复核、验证和待部署事项。生产环境仍以已记录的 V1.1 发布为准。

| 文件 | 安装的运行环境 |
|---|---|
| `base.txt` | 轻量采集、API、Dashboard 与 SQLite 运行环境 |
| `ai.txt` | 基础运行环境，加固定版本的 PyTorch 与 Transformers |
| `postgres.txt` | 基础运行环境，加 PostgreSQL 驱动和连接池 |

请从仓库根目录安装，例如：

```powershell
python -m pip install -r config/requirements/postgres.txt
```

所有固定版本都必须与 `pyproject.toml` 保持同步。
