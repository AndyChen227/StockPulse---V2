# Continuous integration / 持续集成

[English](#english) · [简体中文](#简体中文)

## English

> Current source note (2026-09-06): the [signal correctness update](../../docs/product/signal-quality-correctness.md) documents the new detector/topic versions, date-range behavior, offline review workflow, validation and pending deployment. Production remains the recorded V1.1 release.

`tests.yml` is the repository's single CI workflow. It protects six release
paths: Python 3.11, Python 3.12, the Dashboard service image, the pinned-model
Job image, the PostgreSQL 17 integration contract, and desktop/mobile browser behavior. Dependencies come from
`config/requirements/`; container definitions come from `containers/`.

Keep workflow changes aligned with the local test commands and the two
production container contracts. CI may validate code and build artifacts, but
it never receives production credentials or deploys infrastructure.

---

## 简体中文

> 当前源码说明（2026-09-06）：[信号正确性更新](../../docs/product/signal-quality-correctness.md)集中说明新版检测器／话题、日期范围、离线复核、验证和待部署事项。生产环境仍以已记录的 V1.1 发布为准。

`tests.yml` 是仓库唯一的 CI 工作流，保护六条发布路径：Python 3.11、
Python 3.12、Dashboard 服务镜像、固定模型 Job 镜像，PostgreSQL 17 集成契约，以及桌面／移动端浏览器行为。依赖来自 `config/requirements/`，容器定义来自 `containers/`。

修改工作流时，必须与本地测试命令和两个生产容器契约保持一致。CI 只验证
代码与构建产物，不接收生产凭证，也不会部署基础设施。
