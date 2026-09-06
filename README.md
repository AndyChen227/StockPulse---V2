<div align="center">

# StockPulse

### Explainable TSLA investor-sentiment monitoring

#### A small, auditable signal pipeline—not a trading bot

**Collect · Analyze · Compare · Explain**

[![CI](https://github.com/AndyChen227/StockPulse---V2/actions/workflows/tests.yml/badge.svg)](https://github.com/AndyChen227/StockPulse---V2/actions)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Dashboard%20API-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Cloud](https://img.shields.io/badge/Google%20Cloud-V1%20live-4285F4?logo=googlecloud&logoColor=white)](docs/operations/google-cloud-runbook.md)
[![License](https://img.shields.io/badge/License-MIT-2EA44F)](LICENSE)

[English](#english) · [简体中文](#简体中文)

</div>

---

# English

> Current source note (2026-09-06): the [signal correctness update](docs/product/signal-quality-correctness.md) documents the new detector/topic versions, date-range behavior, offline review workflow, validation and pending deployment. Production remains the recorded V1.1 release.

> **Current state — 2026-08-21:** V1 is live in GCP project `stockpulse-production`. The IAP-protected Dashboard, Cloud SQL PostgreSQL 17, Pipeline v3 Cloud Run Job, Gmail notifications, two no-retry weekday Scheduler triggers, external Job-failure alert, and backup controls have been production-validated. Historical SQLite migration was skipped because no local snapshot existed. The isolated Cloud SQL restore drill is explicitly deferred after an HTTP 403 response before instance creation.

> **Source update — 2026-08-28:** The no-cost V1.1 signal-clarity upgrade is merged in commit [`fde13dc`](https://github.com/AndyChen227/StockPulse---V2/commit/fde13dc4e3a2451d31ebdde6f00710051de95891). It labels all counts as bounded samples, exposes four sample-adequacy states, derives Morning/Evening Eastern collection sessions, and allows materially changed same-day anomaly alerts while suppressing identical duplicates. V1.1 was deployed on 2026-09-02; the September 6 correctness changes below are source-only and do not increase Apify usage.

## What StockPulse does

StockPulse is a cost-aware monitoring product for **Tesla (TSLA) investor discussions on Stocktwits**. It collects a deliberately small data sample through Apify, preserves historical records, applies versioned AI sentiment and topic analysis, and explains unusual changes relative to a historical baseline.

It answers four practical questions:

1. What are investors discussing now?
2. How does current sentiment compare with recent history?
3. Is the change unusual?
4. Which topics and source messages explain the change?

StockPulse is an informational monitoring tool. It does **not** predict prices, execute trades, or provide financial advice.

## StockPulse in 60 seconds

Imagine an analyst who checks a small, fixed sample of TSLA investor posts twice
each weekday, labels their direction, groups the reasons people are talking,
compares today with recent history, and saves the evidence behind every result.
StockPulse automates that routine while keeping paid collection, AI versions,
and cloud operations bounded and auditable.

| Step | Plain-English question | What the system does | Durable evidence |
|---:|---|---|---|
| 1️⃣ Collect | “What was just posted?” | Requests at most five TSLA messages through a cost-capped Apify Actor. | External run ID, limits, timestamps, raw local snapshot |
| 2️⃣ Validate | “Can this record be trusted structurally?” | Normalizes UTC time, validates fields, and deduplicates by Stocktwits `messageId`. | Canonical message row and run counters |
| 3️⃣ Analyze | “Is the post Bullish, Neutral, or Bearish—and about what?” | Runs a pinned sentiment model and a versioned, explainable topic taxonomy. | Label, confidence, matched terms, model/topic versions |
| 4️⃣ Compare | “Is today different from recent history?” | Builds daily metrics and evaluates a replayable 28-day anomaly baseline. | Versioned metric and anomaly records |
| 5️⃣ Explain | “Why did the signal move?” | Shows trends, topics, representative source messages, and run history. | Read-only Dashboard backed by PostgreSQL |
| 6️⃣ Notify | “Does the owner need attention?” | Sends deduplicated summaries or anomaly/failure alerts; infrastructure failures have a separate Cloud Monitoring path. | Notification fingerprint and cloud incident trail |

### What the labels mean

| Symbol | Meaning |
|---|---|
| ✅ | Implemented and production-validated in V1 |
| 🔒 | Intentionally locked because enabling it would add security or cost risk |
| 🧪 | Working, but still needs a larger evidence set or calibration |
| ⏳ | Explicit post-V1 follow-up; not silently presented as complete |
| 💸 | May spend external credits and therefore requires a hard limit and explicit trigger |

## Product at a glance

| Area | Current implementation |
|---|---|
| Scope | TSLA only; Stocktwits discussions |
| Collection | Apify Actor with item, runtime, and cost ceilings |
| Schedule | Weekdays at **9:15 AM** and **6:00 PM**, `America/New_York` |
| Analysis | Pinned Twitter-RoBERTa sentiment, versioned topics, explainable anomaly rules |
| History | Messages, runs, metrics, topics, anomalies, versions, errors, and external IDs |
| Local database | SQLite |
| Production database | Cloud SQL for PostgreSQL 17 deployed and connected to the live Dashboard |
| Web product | Responsive FastAPI Dashboard with overview, trends, messages, and run history |
| Cloud runtime | Private Cloud Run service + Cloud Run Job + two Scheduler jobs + Cloud SQL |
| Deployment status | **V1 live:** Dashboard, Pipeline v3, Gmail notifications, both Scheduler triggers, monitoring alert, and backups validated |

## Dashboard

The Dashboard is served by the FastAPI application and requires no separate frontend server. It includes:

- Overview cards for sentiment score, bounded sample size, sample status, confidence, anomaly state, and latest run
- Bullish, Neutral, and Bearish distribution
- Date-range sentiment and bounded-sample history
- Current and historical discussion topics
- Explainable anomaly detail
- Searchable, filterable, cursor-paginated source-message explorer
- Complete collection and analysis run history
- Loading, empty, error, readiness, and responsive mobile states

Refreshing or filtering the Dashboard is read-only and cannot spend Apify credits. The visible collection control remains locked until browser identity, CSRF protection, cloud dispatch, and distributed idempotency are complete.

## End-to-end architecture

```mermaid
flowchart LR
    A["💬 Stocktwits<br/>TSLA posts"] --> B["💸 Apify Actor<br/>max 5 · max $0.05"]
    J["⏰ Cloud Scheduler<br/>09:15 + 18:00 ET weekdays"] --> C
    B --> C["⚙️ Cloud Run Job<br/>Pipeline v3"]
    C --> D["🧹 Validate<br/>normalize · deduplicate"]
    D --> E["🧠 Analyze<br/>sentiment · topics"]
    E --> F["📈 Compare<br/>metrics · anomalies"]
    F --> G[("🗄️ Cloud SQL<br/>PostgreSQL 17")]
    G --> H["🖥️ Cloud Run<br/>Dashboard + read API"]
    H --> I["🔐 Owner<br/>direct IAP"]
    F --> K["✉️ Gmail<br/>summary · anomaly · failure"]
    L["🚨 Cloud Monitoring<br/>infrastructure errors"] -.-> K
```

For local development, the same application uses SQLite. Cloud Run filesystems are disposable, so SQLite is intentionally not the production source of truth.

The two notification paths are deliberately independent: application email can
describe pipeline results after the container starts, while Cloud Monitoring can
still report readiness or startup failures that occur before application code
runs.

## What is complete

- Cost-capped Apify collection, validation, canonical UTC timestamps, and `messageId` deduplication
- Raw local snapshots and durable structured run records
- SQLite schema migration history and protection against unsupported newer schemas
- Backend-neutral repository contract with SQLite and PostgreSQL implementations
- Versioned sentiment analysis with a pinned model revision and explicit confidence threshold
- Safe, idempotent reanalysis behavior and low-confidence tracking
- A reproducible 150-example synthetic finance-direction benchmark with a 105/45 development/held-out split and a documented FinBERT comparison
- Versioned multi-label TSLA topic taxonomy and representative-message ranking
- Daily sentiment, volume, confidence, and topic metrics
- A versioned 28-day rolling-median anomaly baseline with topic-shift evidence
- Read-only REST API and guarded, disabled-by-default collection action contract
- Polished responsive Dashboard
- Cloud Run service image and separate pinned-model Job image
- Transactional, repeatable SQLite-to-PostgreSQL migration tooling
- Production configuration preflight for service and Job
- Offline-reviewed deployment renderer requiring immutable image digests and numeric secret versions
- Two no-retry weekday Scheduler contracts at 09:15 and 18:00 Eastern
- GitHub Actions validation on Python 3.11 and 3.12, both containers, and PostgreSQL
- Production Pipeline v3 by immutable image digest, with a successful bounded five-message end-to-end run
- Daily-summary, anomaly-test, and failure-test Gmail delivery with durable duplicate suppression
- Both weekday Scheduler triggers validated end to end with no automatic retries
- External Cloud Monitoring email alert for Cloud Run Job errors
- Daily Cloud SQL backups, seven-day PITR, deletion protection, and a successful on-demand acceptance backup

The complete milestone-by-milestone record is in [Project History](docs/product/project-history.md).

## What is deliberately not complete

- Historical SQLite migration was intentionally skipped because no local database snapshot was found
- Browser-triggered collection remains disabled
- The isolated restore-to-new-instance drill is deferred; the 2026-08-21 attempt received HTTP 403 before creating a resource
- The 150-example synthetic benchmark remains provisional and needs real-message and second-review evidence
- Topic and anomaly thresholds need calibration against a representative production history
- Durable cloud archival of raw Apify JSON snapshots is not yet designed

## Run locally

Requirements: Python 3.11 or 3.12.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
stockpulse-api
```

Open:

- Dashboard: `http://localhost:8080`
- Interactive API documentation: `http://localhost:8080/docs`
- Health: `http://localhost:8080/api/v1/health`

An empty database is valid and shows intentional empty states. Starting the Dashboard never starts a paid Apify run.

### Optional AI and PostgreSQL dependencies

```powershell
python -m pip install -e ".[ai,postgres]"
```

Copy `config/env.example` to an untracked root `.env` only when collection is required. Never commit API tokens or database credentials.

### Explicit collection commands

```powershell
# Preview limits without calling Apify.
stockpulse --dry-run

# This command can start a paid, bounded Actor run.
stockpulse --collect

# Analyze records missing the current analysis version.
stockpulse --analyze

# Display recent operational history.
stockpulse --runs
```

The default collection contract is intentionally small: at most 5 items, a 60-second Actor timeout, and a maximum recorded cost ceiling of USD 0.05 per run.

## Test and validation

```powershell
python -m unittest discover -s tests -v
python -m compileall -q src tests
```

The bilingual-documentation audit raised the 2026-08-21 local V1 baseline to
**151 tests: 143 passed and 8 PostgreSQL integration tests were skipped locally
as designed**. GitHub Actions supplies PostgreSQL 17 for those integration cases
and validates Python 3.11, Python 3.12, the service image, and the AI Job image.

## Approved first cloud release

The deployed first-release configuration and remaining boundaries are:

| Decision | Approved value |
|---|---|
| Region | `us-west1` |
| Access | Direct Cloud Run IAP; owner Google account only |
| Service | Scale to zero; maximum one instance initially |
| Database | PostgreSQL 17, `db-f1-micro`, single-zone, non-HA |
| Backups | Daily backup, 7-day PITR, deletion protection, successful on-demand backup; isolated restore drill deferred |
| Schedule | Weekdays 09:15 and 18:00 `America/New_York`; no retries |
| Budget | USD 20 monthly alert budget at 50%, 80%, and 100% |
| Credits | USD 300 Google Cloud trial credit confirmed and attached |
| Manual collection | Locked in the first release |

V1.1 was deployed from GitHub `main` commit `13361ce` on 2026-09-02. The
Dashboard and Pipeline use immutable Artifact Registry digests, the new
Dashboard revision is live behind direct IAP, and a bounded five-message
Pipeline execution completed successfully. Existing Cloud Run, Scheduler,
database, secret, retry, and paid-collection boundaries were retained. Full
release evidence is recorded in the [Google Cloud Launch Runbook](docs/operations/google-cloud-runbook.md#13-v11-production-deployment--2026-09-02).

The trial credit and billing attachment were confirmed in the authenticated Google Cloud console. A budget alert warns about spend; it does not automatically cap or stop resources.

Follow [Google Cloud Launch Runbook](docs/operations/google-cloud-runbook.md) in order. Rendering deployment files is offline and does not create resources; applying them is a separate owner-approved action.

## Documentation

Start with the [Documentation Guide](docs/README.md).

| Document | Purpose |
|---|---|
| [Project History](docs/product/project-history.md) | Complete bilingual milestone and PR record |
| [Product and Delivery Plan](docs/product/project-plan.md) | Current status, remaining work, and definition of done |
| [Google Cloud Launch Runbook](docs/operations/google-cloud-runbook.md) | Provisioning, IAM, cost, backup, validation, and rollback |
| [Dashboard](docs/product/dashboard.md) | UI views and safety boundary |
| [Product API](docs/architecture/api.md) | Endpoint and response contracts |
| [PostgreSQL](docs/architecture/postgresql.md) | Production repository and migration behavior |
| [Cloud Run](docs/architecture/cloud-run.md) | Container and runtime contracts |
| [Sentiment Evaluation](docs/analysis/sentiment-evaluation.md) | Benchmark and model comparison |
| [Topic Analysis](docs/analysis/topic-analysis.md) | Taxonomy and representatives |
| [Anomaly Detection](docs/analysis/anomaly-detection.md) | Baseline, rules, and replay behavior |

## Repository map

For a description of every tracked file and the safest place to make a change,
see the [Repository Guide](docs/reference/repository-guide.md). Every major directory also
contains a short bilingual `README.md` that explains its purpose and boundaries.

```text
StockPulse-V2/
├── config/                environment template and grouped dependency sets
├── containers/            service and pipeline Job Docker definitions
├── data/                  ignored local runtime data (not the cloud source of truth)
├── deploy/                reviewed offline Google Cloud deployment templates
├── docs/                  product, architecture, analysis, and operations documentation
├── evaluations/           reproducible sentiment evaluation data and results
├── src/stockpulse/        application, analysis, repositories, API, and web UI
└── tests/                 unit, contract, container, migration, and integration tests
```

## License and disclaimer

MIT licensed. StockPulse is for engineering and informational research only and is not financial advice.

---

# 简体中文

> 当前源码说明（2026-09-06）：[信号正确性更新](docs/product/signal-quality-correctness.md)集中说明新版检测器／话题、日期范围、离线复核、验证和待部署事项。生产环境仍以已记录的 V1.1 发布为准。

> **当前状态（2026-08-21）：** V1 已在 GCP 项目 `stockpulse-production` 正式上线。受 IAP 保护的 Dashboard、Cloud SQL PostgreSQL 17、Pipeline v3 Cloud Run Job、Gmail 通知、两个不自动重试的工作日 Scheduler、外部 Job 失败告警和备份控制均已通过生产验证。由于不存在本地 SQLite 快照，历史迁移已跳过。Cloud SQL 独立恢复演练在创建实例前收到 HTTP 403，因此被明确暂缓。

> **源码更新（2026-08-28）：** 零新增费用的 V1.1 信号解释升级已通过提交 [`fde13dc`](https://github.com/AndyChen227/StockPulse---V2/commit/fde13dc4e3a2451d31ebdde6f00710051de95891) 合并。它将所有数量明确标记为有界样本，增加四级样本状态，按美东时间推导 Morning/Evening 采集时段，并在抑制相同重复提醒的同时允许发送同日发生实质变化的异常更新。V1.1 已于 2026-09-02 部署到 GCP；9 月 6 日正确性修复尚未部署，也不会增加 Apify 使用量。

## StockPulse 是什么

StockPulse 是一个注重成本控制的 **Tesla（TSLA）Stocktwits 投资者讨论监测产品**。它通过 Apify 采集规模受控的数据，保留完整历史，执行带版本的 AI 情绪与话题分析，并通过历史基线解释异常变化。

它回答四个实际问题：

1. 投资者现在正在讨论什么？
2. 当前情绪与近期历史相比如何？
3. 这种变化是否异常？
4. 哪些话题和原始消息可以解释这种变化？

StockPulse 只提供信息监测，不预测股价、不执行交易，也不构成投资建议。

## 60 秒看懂 StockPulse

可以把 StockPulse 想成一位每天工作两次的研究助理：它只读取一小批有明确
成本上限的 TSLA 投资者帖子，判断讨论方向、归纳讨论原因、与近期历史比较，
并把每个结论背后的原始证据保存下来。StockPulse 将这套流程自动化，同时让
付费采集、AI 版本和云端运行都保持可控、可追踪、可复查。

| 步骤 | 通俗问题 | 系统做什么 | 留下什么证据 |
|---:|---|---|---|
| 1️⃣ 采集 | “刚刚发布了什么？” | 通过有成本上限的 Apify Actor 请求最多五条 TSLA 消息。 | 外部运行 ID、限制、时间戳、本地原始快照 |
| 2️⃣ 校验 | “这条记录在结构上可靠吗？” | 统一 UTC 时间、校验字段，并按 Stocktwits `messageId` 去重。 | 标准消息记录与运行计数 |
| 3️⃣ 分析 | “它偏多、中性还是偏空？在讨论什么？” | 运行固定版本情绪模型和可解释、版本化的话题体系。 | 标签、置信度、命中词、模型与话题版本 |
| 4️⃣ 比较 | “今天与近期历史相比是否特别？” | 生成每日指标，并使用可重放的 28 天异常基线。 | 版本化指标与异常记录 |
| 5️⃣ 解释 | “信号为什么变化？” | 展示趋势、话题、代表原文和完整运行历史。 | 由 PostgreSQL 支撑的只读 Dashboard |
| 6️⃣ 通知 | “所有者是否需要关注？” | 发送去重后的摘要、异常或失败邮件；基础设施失败另由 Cloud Monitoring 告警。 | 通知指纹与云端事件记录 |

### 状态图例

| 符号 | 含义 |
|---|---|
| ✅ | V1 已实现并通过生产验证 |
| 🔒 | 因安全或成本风险而有意锁定 |
| 🧪 | 功能可以工作，但仍需更大样本或进一步校准 |
| ⏳ | 明确列出的 V1 后续事项，不会假装已经完成 |
| 💸 | 可能消耗外部额度，因此必须显式触发并设置硬上限 |

## 产品概览

| 领域 | 当前实现 |
|---|---|
| 范围 | 仅 TSLA；Stocktwits 讨论 |
| 采集 | Apify Actor，并限制条数、运行时间和成本 |
| 计划时间 | 每个工作日美东时间 **上午 9:15** 和 **下午 6:00** |
| 分析 | 固定版本的 Twitter-RoBERTa、版本化话题和可解释异常规则 |
| 历史 | 消息、任务、指标、话题、异常、版本、错误和外部运行 ID |
| 本地数据库 | SQLite |
| 生产数据库 | Cloud SQL for PostgreSQL 17 已部署并连接线上 Dashboard |
| Web 产品 | 响应式 FastAPI Dashboard，包含概览、趋势、消息和运行历史 |
| 云端运行环境 | 私有 Cloud Run 服务 + Cloud Run Job + 两个 Scheduler 任务 + Cloud SQL |
| 部署状态 | **V1 已上线：** Dashboard、Pipeline v3、Gmail 通知、两个 Scheduler、监控告警和备份均已验证 |

## Dashboard

Dashboard 由 FastAPI 应用直接提供，不需要额外的前端服务器，包含：

- 情绪分数、有界样本量、样本状态、置信度、异常状态和最近一次运行的概览卡片
- Bullish、Neutral、Bearish 分布
- 可选日期范围的情绪和有界样本历史
- 当前与历史讨论话题
- 可解释的异常详情
- 支持搜索、筛选和游标分页的原始消息浏览器
- 完整的采集与分析运行历史
- 加载、空数据、错误、就绪状态和移动端响应式界面

刷新或筛选 Dashboard 只读取数据，不会消耗 Apify 额度。界面中的采集按钮会继续保持锁定，直到浏览器身份验证、CSRF 防护、云端任务触发和分布式幂等性全部完成。

## 端到端架构

```mermaid
flowchart LR
    A["💬 Stocktwits<br/>TSLA 帖子"] --> B["💸 Apify Actor<br/>最多 5 条 · 最高 $0.05"]
    J["⏰ Cloud Scheduler<br/>工作日美东 09:15 与 18:00"] --> C
    B --> C["⚙️ Cloud Run Job<br/>Pipeline v3"]
    C --> D["🧹 校验<br/>标准化 · 去重"]
    D --> E["🧠 分析<br/>情绪 · 话题"]
    E --> F["📈 比较<br/>指标 · 异常"]
    F --> G[("🗄️ Cloud SQL<br/>PostgreSQL 17")]
    G --> H["🖥️ Cloud Run<br/>Dashboard 与只读 API"]
    H --> I["🔐 所有者<br/>直接 IAP"]
    F --> K["✉️ Gmail<br/>摘要 · 异常 · 失败"]
    L["🚨 Cloud Monitoring<br/>基础设施错误"] -.-> K
```

本地开发使用同一套应用和 SQLite。Cloud Run 的文件系统并不持久，因此生产环境不会把 SQLite 作为历史数据的最终来源。

两条通知路径是有意分开的：应用邮件负责容器启动后的流水线结果；Cloud
Monitoring 则能覆盖应用代码尚未运行时发生的资源就绪或容器启动失败。

## 已完成的工作

- 带成本上限的 Apify 采集、数据校验、UTC 时间标准化和 `messageId` 去重
- 本地原始 JSON 快照和持久化结构化运行记录
- SQLite 模式迁移历史，以及阻止旧程序打开未来数据库模式的保护
- 与后端无关的仓库契约，以及 SQLite 和 PostgreSQL 两种实现
- 固定模型 revision、明确置信度阈值的版本化情绪分析
- 安全、幂等的重新分析行为和低置信度记录
- 可复现的 150 条合成金融方向基准（105 条开发集／45 条保留集），以及有记录的 FinBERT 对比
- 版本化、多标签的 TSLA 话题体系和代表消息排序
- 每日情绪、讨论量、置信度和话题指标
- 版本化的 28 天滚动中位数异常基线，并加入话题变化证据
- 只读 REST API，以及默认禁用、受保护的采集操作契约
- 完整的响应式 Dashboard
- Cloud Run 服务镜像和独立的固定模型 Job 镜像
- 事务化、可重复执行的 SQLite 到 PostgreSQL 迁移工具
- 服务与 Job 的生产配置预检
- 离线部署渲染器，强制不可变镜像摘要和数字化 Secret 版本
- 两个不自动重试的工作日计划：美东 09:15 与 18:00
- Python 3.11、3.12、两个容器和 PostgreSQL 的 GitHub Actions 验证
- 使用不可变镜像摘要部署的生产 Pipeline v3，以及一次成功的五条消息有界端到端运行
- 每日摘要、异常 TEST、失败 TEST 三类 Gmail 通知和持久化去重
- 两个不自动重试的工作日 Scheduler 已完成端到端验证
- 针对 Cloud Run Job 错误的独立 Cloud Monitoring 邮件告警
- Cloud SQL 每日备份、7 天 PITR、删除保护和成功的按需验收备份

完整的逐项里程碑记录，请阅读[项目历程](docs/product/project-history.md)。

## 明确尚未完成的工作

- 由于没有找到本地 SQLite 数据库快照，历史迁移已明确跳过
- 浏览器触发采集仍处于禁用状态
- 独立恢复到新实例的演练暂缓；2026-08-21 的尝试在创建资源前收到 HTTP 403
- 150 条合成情绪基准仍是临时基线，需要真实消息证据与第二人复核
- 话题和异常阈值仍需基于有代表性的生产历史进行校准
- Apify 原始 JSON 的云端持久归档方案尚未设计

## 本地运行

要求 Python 3.11 或 3.12。

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
stockpulse-api
```

打开：

- Dashboard：`http://localhost:8080`
- API 交互文档：`http://localhost:8080/docs`
- 健康检查：`http://localhost:8080/api/v1/health`

空数据库是正常状态，页面会显示明确的空数据界面。启动 Dashboard 永远不会自动触发付费 Apify 任务。

### 可选 AI 与 PostgreSQL 依赖

```powershell
python -m pip install -e ".[ai,postgres]"
```

只有需要采集时，才把 `config/env.example` 复制为根目录下不受 Git 跟踪的 `.env`。绝不要提交 API Token 或数据库密码。

### 明确触发的采集命令

```powershell
# 只预览限制，不调用 Apify。
stockpulse --dry-run

# 可能启动一个付费但有明确上限的 Actor 任务。
stockpulse --collect

# 分析尚未使用当前版本处理的记录。
stockpulse --analyze

# 显示最近运行历史。
stockpulse --runs
```

默认采集契约刻意保持很小：最多 5 条、Actor 超时 60 秒、每次运行记录的成本上限为 0.05 美元。

## 测试与验证

```powershell
python -m unittest discover -s tests -v
python -m compileall -q src tests
```

完成 2026-08-28 的 V1.1 信号解释升级后，本地基线增加到 **151 项测试：143 项
通过，8 项 PostgreSQL 集成测试按设计在本地跳过**。GitHub Actions 会为这些
集成测试提供 PostgreSQL 17，并验证 Python 3.11、Python 3.12、服务镜像和
AI Job 镜像。

## 已批准的首个云端版本方案

首个云端版本已经部署的配置和剩余边界如下：

| 决策 | 已批准值 |
|---|---|
| 区域 | `us-west1` |
| 访问 | Cloud Run 直接使用 IAP，仅允许所有者 Google 账号 |
| 服务 | 可缩容到零，初期最多一个实例 |
| 数据库 | PostgreSQL 17、`db-f1-micro`、单区、非高可用 |
| 备份 | 每日备份、7 天时间点恢复、删除保护、成功的按需备份；独立恢复演练暂缓 |
| 计划 | 工作日 `America/New_York` 09:15 与 18:00，不自动重试 |
| 预算 | 每月 20 美元提醒预算，阈值 50%、80%、100% |
| 赠金 | 已确认并关联 300 美元 Google Cloud 试用额度 |
| 手动采集 | 首个版本继续锁定 |

V1.1 已于 2026-09-02 从 GitHub `main` 提交 `13361ce` 部署。Dashboard 与
Pipeline 均使用 Artifact Registry 不可变摘要，新 Dashboard revision 已在直接
IAP 后上线，一次五条消息的有界 Pipeline 执行成功完成。现有 Cloud Run、
Scheduler、数据库、Secret、重试和付费采集边界均保持不变。完整发布证据见
[Google Cloud 上线运行手册](docs/operations/google-cloud-runbook.md#13-v11-生产部署--2026-09-02)。

试用额度和 Billing 关联已在登录后的 Google Cloud 控制台确认。预算提醒只负责告警，不会自动限制或停止支出。

部署必须按顺序遵循 [Google Cloud 上线运行手册](docs/operations/google-cloud-runbook.md)。渲染部署文件是完全离线的，不会创建资源；应用这些文件属于另一项需要所有者明确批准的操作。

## 文档导航

建议从[文档指南](docs/README.md)开始。

| 文档 | 用途 |
|---|---|
| [项目历程](docs/product/project-history.md) | 完整的双语里程碑与 PR 记录 |
| [产品与交付计划](docs/product/project-plan.md) | 当前状态、剩余工作和完成标准 |
| [Google Cloud 上线运行手册](docs/operations/google-cloud-runbook.md) | 资源配置、IAM、成本、备份、验证与回滚 |
| [Dashboard](docs/product/dashboard.md) | UI 视图与安全边界 |
| [产品 API](docs/architecture/api.md) | 接口与响应契约 |
| [PostgreSQL](docs/architecture/postgresql.md) | 生产仓库与迁移行为 |
| [Cloud Run](docs/architecture/cloud-run.md) | 容器与运行时契约 |
| [情绪评估](docs/analysis/sentiment-evaluation.md) | 基准与模型对比 |
| [话题分析](docs/analysis/topic-analysis.md) | 话题体系与代表消息 |
| [异常检测](docs/analysis/anomaly-detection.md) | 基线、规则与历史重放 |

## 仓库结构

如果需要查看每个受 Git 跟踪文件的用途，以及修改某项功能时应从哪里开始，
请阅读[仓库指南](docs/reference/repository-guide.md)。每个主要目录也包含一份简短的
双语 `README.md`，说明该目录的用途和边界。

```text
StockPulse-V2/
├── config/                环境模板和分类依赖集合
├── containers/            服务与流水线 Job 的 Docker 定义
├── data/                  被忽略的本地运行数据，不是云端事实来源
├── deploy/                已审查的离线 Google Cloud 部署模板
├── docs/                  产品、架构、分析和运维文档
├── evaluations/           可复现的情绪评估数据和结果
├── src/stockpulse/        应用、分析、数据仓库、API 和 Web UI
└── tests/                 单元、契约、容器、迁移和集成测试
```

## 许可证与免责声明

本项目采用 MIT License。StockPulse 仅用于工程与信息研究，不构成投资建议。
