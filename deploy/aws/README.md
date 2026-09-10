# AWS Deployment / AWS 部署

[English](#english) · [简体中文](#简体中文)

> Status: Step 3 in progress — ECR images, network, and private database deployed; ECS runtime is next
>
> This directory does not yet create or change any AWS resource.

## English

### Purpose

This directory will contain the AWS deployment for the existing StockPulse
application. AWS is a second deployment target in the same repository; it is
not a fork, a replacement repository, or permission to retire the validated
Google Cloud production environment.

### Planned service map

| StockPulse responsibility | AWS service |
|---|---|
| Container images | Amazon ECR |
| Dashboard/API | Amazon ECS service on AWS Fargate |
| Bounded AI pipeline | One-off Amazon ECS task on AWS Fargate |
| Weekday schedules | Amazon EventBridge Scheduler |
| PostgreSQL datastore | Amazon RDS for PostgreSQL |
| Runtime credentials | AWS Secrets Manager |
| Logs and failure alerts | Amazon CloudWatch |
| Dashboard access | Application Load Balancer and Amazon Cognito |
| Email notifications | Amazon SES, after a separate delivery decision |

The existing service and job Dockerfiles remain the shared application
artifacts. AWS-specific files must configure infrastructure around those
images instead of duplicating application code.

### Safety boundaries

- `collection_enabled` is `false` in the checked-in example configuration.
- Google Cloud remains the only scheduled collector until an explicit cutover
  decision is recorded. Both clouds must never collect the same session.
- No Terraform/CDK apply, AWS console provisioning, paid Apify request, or
  database migration is part of Step 1.
- Real AWS account IDs, email addresses, database passwords, API tokens, and
  secret values must never be committed.
- A cost estimate, AWS Budget, least-privilege IAM review, and owner approval
  are required before creating persistent or scheduled resources.
- The first AWS validation must use demo data or one explicitly approved,
  bounded manual pipeline run. Automatic retries remain disabled initially.

### Delivery steps

1. **Repository boundary — complete:** add this directory, a safe example
   configuration, an architecture decision, and validation tests.
2. **Offline infrastructure — in progress:** [`network.yaml`](network.yaml)
   defines the VPC, two public subnets, two isolated database subnets, routing,
   and security-group trust chain. It creates no compute, database, schedule,
   NAT gateway, or paid collection by itself until explicitly deployed as a
   CloudFormation stack. [`database.yaml`](database.yaml) defines an encrypted,
   private PostgreSQL 17 RDS instance with an AWS-managed master password,
   one-day automated backup retention compatible with the AWS Free Plan,
   deletion protection, and snapshot retention.
3. **AWS foundation:** after owner approval, create budgets, IAM roles, image
   repositories, networking, and secrets without secret values in Git.
4. **Read-only Dashboard:** deploy the Dashboard against demo or approved
   PostgreSQL data and protect it with authentication.
5. **Manual pipeline acceptance:** run one bounded pipeline task and verify
   database records, logs, idempotency, and failure behavior.
6. **Optional scheduler cutover:** enable AWS schedules only after disabling
   the equivalent Google Cloud collection schedules and recording rollback.

The current live-resource checkpoint and exact continuation procedure are in
the [AWS deployment runbook](../../docs/operations/aws-deployment-runbook.md).

The non-secret shape for future deployment inputs is in
[`config.example.json`](config.example.json). Copy it to an ignored local file
only when Step 2 begins.

---

## 简体中文

### 用途

本目录用于保存现有 StockPulse 应用的 AWS 部署。AWS 是同一个仓库中的第二个
部署目标；它不是代码分叉、不是第二个仓库，也不代表可以停止已经验证的
Google Cloud 生产环境。

### 计划服务映射

| StockPulse 职责 | AWS 服务 |
|---|---|
| 容器镜像 | Amazon ECR |
| Dashboard/API | Amazon ECS service on AWS Fargate |
| 有界 AI 流水线 | One-off Amazon ECS task on AWS Fargate |
| 工作日定时任务 | Amazon EventBridge Scheduler |
| PostgreSQL 数据库 | Amazon RDS for PostgreSQL |
| 运行凭据 | AWS Secrets Manager |
| 日志与失败告警 | Amazon CloudWatch |
| Dashboard 访问控制 | Application Load Balancer 与 Amazon Cognito |
| 邮件通知 | Amazon SES；需另行决定投递方式后启用 |

现有 service 与 job Dockerfile 继续作为两套云共享的应用构件。AWS 文件只在
镜像外围配置基础设施，不复制应用代码。

### 安全边界

- 受 Git 跟踪的示例配置把 `collection_enabled` 固定为 `false`。
- 在明确记录切换决定前，Google Cloud 仍是唯一的定时采集方；两套云绝不能
  同时采集同一时段。
- 第一步不包含 Terraform/CDK apply、AWS 控制台资源创建、付费 Apify 请求或
  数据库迁移。
- 禁止提交真实 AWS Account ID、邮箱、数据库密码、API Token 或 Secret 值。
- 创建持续运行或定时资源前，必须完成费用估算、AWS Budget、最小权限 IAM
  审查并取得所有者批准。
- AWS 首次验证只能使用演示数据，或执行一次得到明确批准且有严格上限的手动
  流水线；初期继续禁用自动重试。

### 交付步骤

1. **仓库边界——已完成：**增加本目录、安全示例配置、架构决策和验证测试。
2. **离线基础设施——进行中：**[`network.yaml`](network.yaml) 定义 VPC、两个
   公共子网、两个隔离数据库子网、路由和 Security Group 信任链。只有明确部署
   为 CloudFormation Stack 时才会创建网络；模板本身不创建计算、数据库、
   Scheduler、NAT Gateway 或付费采集。[`database.yaml`](database.yaml) 定义了
   加密且不可公网访问的 PostgreSQL 17 RDS 实例，并使用 AWS 托管主密码、兼容
   AWS Free Plan 的 1 天自动备份保留期、删除保护和 Snapshot 保留策略。
3. **AWS 基础：**所有者批准后，再建立预算、IAM Role、镜像仓库、网络与
   Secret；Secret 值绝不进入 Git。
4. **只读 Dashboard：**使用演示数据或获批 PostgreSQL 数据部署 Dashboard，
   并启用身份验证。
5. **手动流水线验收：**运行一次有界流水线，检查数据库记录、日志、幂等性和
   失败行为。
6. **可选 Scheduler 切换：**只有先禁用对应 Google Cloud 采集计划并记录回滚
   方法，才可以启用 AWS 定时任务。

当前真实资源检查点与精确续作流程位于
[AWS 部署运行手册](../../docs/operations/aws-deployment-runbook.md)。

未来部署输入的无 Secret 结构位于
[`config.example.json`](config.example.json)。只有开始第二步时，才把它复制为
被 Git 忽略的本地配置。
