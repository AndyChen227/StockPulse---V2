# ADR 0002: Add AWS as a Parallel Deployment Target / 将 AWS 增加为并行部署目标

[English](#english) · [简体中文](#简体中文)

## English

### Status

Proposed and approved for incremental repository work. No AWS production
resources have been approved or created by this decision.

### Context

StockPulse already runs on Google Cloud. A second AWS implementation can prove
that its containers, PostgreSQL repository contract, bounded pipeline, and
operational controls are portable. Creating another source repository would
duplicate history and invite the two versions to drift.

Running both schedulers would also duplicate Apify spending and source records.
The AWS work therefore needs an explicit single-collector rule and must begin
with offline files only.

### Decision

Keep one source repository and add AWS-specific deployment files under
`deploy/aws/`. Reuse the existing service and job images and the shared
PostgreSQL application implementation.

The initial AWS target is Amazon ECR, ECS on Fargate, RDS for PostgreSQL,
EventBridge Scheduler, Secrets Manager, CloudWatch, and an authenticated
Application Load Balancer. Email transport is a later choice because Amazon SES
account sandbox and identity requirements must be validated first.

Google Cloud remains the active scheduled production deployment during the
build and read-only validation stages. AWS collection schedules default to off.

### Consequences

Positive outcomes:

- one code history and one application test suite cover both clouds
- the project demonstrates concrete GCP-to-AWS architecture translation
- cloud-specific infrastructure remains isolated from domain logic
- AWS can be removed without changing the working Google Cloud deployment

Tradeoffs:

- AWS adds another infrastructure surface to test and document
- RDS, load balancing, networking, and always-on tasks can create ongoing cost
- IAM, authentication, backup, and recovery need AWS-specific acceptance tests
- only one cloud may own scheduled paid collection at a time

### Revisit triggers

Revisit this decision if AWS costs exceed the approved portfolio budget, the
existing containers cannot meet Fargate constraints, or maintaining two cloud
targets begins to reduce application reliability.

---

## 简体中文

### 状态

已提议，并获准在仓库内分阶段开展工作。本决策没有批准或创建任何 AWS 生产
资源。

### 背景

StockPulse 已经运行在 Google Cloud。增加 AWS 实现可以证明容器、PostgreSQL
仓库契约、有界流水线和运维控制具有可移植性。另建源码仓库会复制历史，并让
两份代码逐渐分叉。

如果两套 Scheduler 同时运行，还会重复消耗 Apify 额度并产生重复来源记录。
因此 AWS 工作必须遵守“只有一个采集方”的规则，并从纯离线文件开始。

### 决策

保留一个源码仓库，在 `deploy/aws/` 中增加 AWS 专用部署文件。继续复用现有
service/job 镜像和共享 PostgreSQL 应用实现。

首个 AWS 目标使用 Amazon ECR、ECS on Fargate、RDS for PostgreSQL、
EventBridge Scheduler、Secrets Manager、CloudWatch 和受身份验证保护的
Application Load Balancer。邮件投递稍后决定，因为必须先验证 Amazon SES
账户 sandbox 与身份要求。

在构建和只读验证阶段，Google Cloud 继续作为正在运行的定时生产环境；AWS
采集计划默认关闭。

### 后果

正面结果：

- 一份代码历史和一套应用测试覆盖两套云；
- 项目能够展示具体的 GCP 到 AWS 架构映射；
- 云专用基础设施与业务逻辑保持隔离；
- 移除 AWS 时不会改变正常工作的 Google Cloud 部署。

需要接受的权衡：

- AWS 增加了一套需要测试和记录的基础设施表面；
- RDS、负载均衡、网络和常驻任务可能产生持续费用；
- IAM、身份验证、备份和恢复需要 AWS 专用验收测试；
- 任一时刻只能由一套云负责定时付费采集。

### 重新评估条件

如果 AWS 成本超过获批的作品集预算、现有容器无法满足 Fargate 限制，或维护
两个云目标开始降低应用可靠性，应重新评估本决策。
