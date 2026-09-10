# AWS Deployment Runbook and Handoff / AWS 部署运行手册与交接记录

[English](#english) · [简体中文](#简体中文)

> Checkpoint date: 2026-09-10
>
> Current checkpoint: ECR images, network stack, and private RDS stack are deployed in `us-west-2`; ECS runtime work has not started
>
> Source repository: the existing StockPulse repository; do not create a second repository

## English

### 1. Purpose and definition of done

This is the resume source of truth for the parallel AWS deployment. It records
what was deployed, why each service exists, how to verify it, what remains, and
the exact checkpoint for a future Codex conversation. Never add passwords,
tokens, temporary console passwords, database URLs, or secret values here.

The AWS deployment is complete only when all of the following are true:

- the Dashboard image and pipeline image are stored immutably in ECR;
- networking and PostgreSQL are managed by CloudFormation;
- the Dashboard runs as an ECS Fargate service behind a protected ALB;
- the pipeline can run once as a bounded ECS Fargate task;
- database migrations, health checks, logs, and one end-to-end acceptance run pass;
- CloudWatch monitoring and rollback instructions are documented;
- AWS schedules remain disabled until the equivalent Google Cloud collector is disabled.

### 2. Architecture and interview explanation

| Responsibility | AWS service | Reason |
|---|---|---|
| Immutable container storage | Amazon ECR | Separates build artifacts from runtime and permits digest-pinned deployment |
| Network boundary | Amazon VPC | Separates public application ingress from isolated database subnets |
| Dashboard/API | Amazon ECS on Fargate | Runs the existing service container without managing EC2 servers |
| Batch AI pipeline | One-off ECS Fargate task | Matches the existing bounded Cloud Run Job behavior |
| Relational data | Amazon RDS for PostgreSQL 17 | Reuses the application's PostgreSQL repository contract |
| Credentials | AWS Secrets Manager | Keeps database and Apify credentials out of Git and task definitions |
| Web ingress | Application Load Balancer | Routes health-checked traffic to the Dashboard task |
| Authentication | ALB authentication with Amazon Cognito, or an explicitly approved owner-only interim control | Prevents anonymous access to the portfolio Dashboard |
| Logs and alarms | Amazon CloudWatch | Centralizes application logs, runtime failures, and operational signals |
| Future schedule | Amazon EventBridge Scheduler | Starts the pipeline task at controlled times after cutover approval |

The core interview story is portability: the same two Dockerfiles and the same
application code run on Google Cloud and AWS, while cloud-specific infrastructure
stays under `deploy/aws/`. The application is not forked.

### 3. Fixed deployment identifiers and safety rules

Use these non-secret identifiers consistently:

| Setting | Value |
|---|---|
| AWS Region | `us-west-2` |
| Environment | `portfolio` |
| Network stack | `stockpulse-network` |
| Database stack | `stockpulse-database` |
| Dashboard ECR repository | `stockpulse-dashboard` |
| Pipeline ECR repository | `stockpulse-pipeline` |
| Image tag from the deployed source commit | `git-bfc030b91fc0` |
| Database name | `stockpulse` |
| Database class | `db.t4g.micro` |
| Database storage | `20 GiB gp3` |

At the start of every new CloudShell session, run:

```bash
export AWS_REGION=us-west-2
export AWS_DEFAULT_REGION=us-west-2
echo "$AWS_REGION"
aws sts get-caller-identity --query '{Account:Account,Arn:Arn}' --output table
```

The ARN should identify the `stockpulse-admin` IAM user, not the root user. Do
not create IAM access keys for this manual deployment. Never paste secret values
into chat, screenshots, Git, shell history, or CloudFormation parameters.

### 4. Completed work and evidence

The following work is complete:

- The AWS root identity and the `stockpulse-admin` IAM identity have MFA.
- `stockpulse-admin` belongs to `stockpulse-admins`. Broad administrator access
  is being used only for this guided portfolio build and should be replaced by
  least privilege after the resource set stabilizes.
- ECR repositories `stockpulse-dashboard` and `stockpulse-pipeline` are immutable
  and scan images on push.
- Dashboard image `git-bfc030b91fc0` was pushed with digest
  `sha256:47d42d2714a1972ba020153b4ef58ec1643261a2c7c6ad7d3dfbba8a2de24807`.
- Pipeline image `git-bfc030b91fc0` was pushed with digest
  `sha256:10b71cc24adcdd70ed9fa414e45bd68981970644fc51a7b97d526d3e38bb12fc`.
- `deploy/aws/network.yaml` was deployed as `stockpulse-network` with status
  `CREATE_COMPLETE`.
- `deploy/aws/database.yaml` was deployed as `stockpulse-database`; the final
  deployment command reported `Successfully created/updated stack`.
- The database is PostgreSQL 17, Single-AZ, encrypted, not publicly accessible,
  protected from deletion, and uses an AWS-managed master password.

Run this checkpoint verification before continuing:

```bash
aws cloudformation describe-stacks \
  --stack-name stockpulse-database \
  --region "$AWS_REGION" \
  --query 'Stacks[0].{Status:StackStatus,Outputs:Outputs[*].[OutputKey,OutputValue]}' \
  --output table
```

Expected status: `CREATE_COMPLETE`. Expected output keys:
`DatabaseEndpoint`, `DatabasePort`, `DatabaseName`,
`DatabaseInstanceIdentifier`, and `MasterSecretArn`. Resource identifiers may be
shared for troubleshooting; actual secret values must not be shared.

### 5. Completed procedure: ECR images

The existing application commit was built twice because the service and job
have different dependency footprints:

```bash
AWS_ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text)"
ECR_HOST="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
IMAGE_TAG="git-bfc030b91fc0"

aws ecr get-login-password --region "$AWS_REGION" \
  | docker login --username AWS --password-stdin "$ECR_HOST"

docker build --file containers/service.Dockerfile \
  --tag "stockpulse-dashboard:${IMAGE_TAG}" .
docker tag "stockpulse-dashboard:${IMAGE_TAG}" \
  "${ECR_HOST}/stockpulse-dashboard:${IMAGE_TAG}"
docker push "${ECR_HOST}/stockpulse-dashboard:${IMAGE_TAG}"

docker build --file containers/job.Dockerfile \
  --tag "stockpulse-pipeline:${IMAGE_TAG}" .
docker tag "stockpulse-pipeline:${IMAGE_TAG}" \
  "${ECR_HOST}/stockpulse-pipeline:${IMAGE_TAG}"
docker push "${ECR_HOST}/stockpulse-pipeline:${IMAGE_TAG}"

docker logout "$ECR_HOST"
```

Do not rebuild these large images unless application code or a Dockerfile
changes. Future ECS task definitions should pin the recorded digests rather
than a mutable tag.

### 6. Completed procedure: network and database

The network stack creates one VPC across two Availability Zones, two public
application subnets, two isolated database subnets, routing, and the security
group chain `ALB -> ECS:8080 -> RDS:5432`. There is no NAT Gateway. ECS tasks
that need outbound internet access will therefore use the public application
subnets with public IP assignment while accepting inbound traffic only through
their security group.

The templates were deployed with:

```bash
aws cloudformation deploy \
  --template-file network.yaml \
  --stack-name stockpulse-network \
  --region "$AWS_REGION" \
  --no-fail-on-empty-changeset

aws cloudformation deploy \
  --template-file database.yaml \
  --stack-name stockpulse-database \
  --region "$AWS_REGION" \
  --parameter-overrides \
    NetworkStackName=stockpulse-network \
    ProjectName=stockpulse \
    EnvironmentName=portfolio \
    DatabaseName=stockpulse \
    DatabaseInstanceClass=db.t4g.micro \
    AllocatedStorageGiB=20 \
  --no-fail-on-empty-changeset
```

The first RDS attempt failed because `BackupRetentionPeriod: 7` exceeded the
new AWS Free Plan limit. CloudFormation safely rolled back. The failed stack
was deleted, the template was changed to one day, and the second deployment
succeeded. This is a useful example of the difference between template syntax
validation and service-level account restrictions.

### 7. Next checkpoint: secret and ECS runtime foundation

This is the exact next stage. Do not create a schedule yet.

1. Verify the database stack with the command in section 4.
2. Inspect the RDS-managed secret metadata without printing its value.
3. Create a separate Secrets Manager secret named
   `stockpulse/portfolio/database-url` containing the complete PostgreSQL URL
   required by `STOCKPULSE_DATABASE_URL`. Construct it without echoing the
   password and URL-encode the username/password.
4. Create an Apify token secret named `stockpulse/portfolio/apify-token`; enter
   its value only through the Secrets Manager protected input.
5. Add and review the next CloudFormation template for:
   - an ECS cluster;
   - task execution and task roles;
   - Dashboard and pipeline CloudWatch log groups;
   - digest-pinned Dashboard and pipeline task definitions;
   - secret injection permissions scoped to the two secret ARNs.
6. Keep the pipeline schedule absent and automatic retries at zero.

Required runtime configuration includes:

```text
STOCKPULSE_ENVIRONMENT=production
STOCKPULSE_DATABASE_BACKEND=postgresql
STOCKPULSE_DATABASE_URL=<from Secrets Manager>
STOCKPULSE_DATABASE_POOL_MIN_SIZE=1
STOCKPULSE_DATABASE_POOL_MAX_SIZE=4
STOCKPULSE_SYMBOL=TSLA
STOCKPULSE_MAX_MESSAGES=5
APIFY_MAX_TOTAL_CHARGE_USD=0.05
```

Only the pipeline task receives `APIFY_API_TOKEN`. The Dashboard must not receive
that token. Email remains disabled during initial AWS acceptance.

### 8. Remaining deployment stages

After the next checkpoint, complete these stages in order:

1. **Dashboard ingress:** create the ALB, target group, listener, owner-approved
   authentication/access control, and an ECS service with desired count one.
2. **Dashboard acceptance:** confirm the target is healthy, open the protected
   URL, and verify `/api/v1/health` without exposing the database publicly.
3. **Database initialization:** allow the application startup migration to
   create the schema, then verify schema version and an empty/demo Dashboard.
4. **Manual pipeline acceptance:** run exactly one ECS task with five messages,
   `$0.05` maximum Actor charge, no retry, and the schedule still disabled.
5. **End-to-end validation:** verify ECS exit code zero, CloudWatch logs, database
   rows, Dashboard data, idempotency, and failure behavior.
6. **Monitoring:** add ECS/ALB alarms, log retention, failure notification, and
   an AWS Budget alert.
7. **Scheduler cutover:** only after explicitly disabling the equivalent Google
   Cloud collection schedules, add EventBridge Scheduler and record rollback.
8. **Delivery automation:** add CI validation and optional digest-based image
   publishing after the manual deployment is stable.

The website should become reachable after stages 1–3. The full AWS deployment
is complete only after manual pipeline and operational acceptance. Scheduler
cutover is optional and must never cause both clouds to collect the same session.

### 9. Recovery, cost, and cleanup rules

- A closed laptop or expired CloudShell session does not stop CloudFormation,
  RDS, ECS, or image pushes already accepted by AWS. CloudShell variables must
  be exported again after a new session.
- On CloudFormation failure, inspect `describe-stack-events` before retrying.
- A stack in `ROLLBACK_COMPLETE` must be diagnosed and then deleted before it
  can be created again.
- Never delete `stockpulse-network` while the database or ECS stacks import its
  outputs.
- RDS deletion protection intentionally blocks accidental deletion. A planned
  teardown must first disable deletion protection and must retain a snapshot.
- ECR, RDS, ALB, public IPv4, logs, Secrets Manager, and Fargate can consume
  credits. Review Billing and Cost Explorer during the build.
- Never enable AWS and Google Cloud collection schedules simultaneously.

Useful failure query:

```bash
aws cloudformation describe-stack-events \
  --stack-name STACK_NAME \
  --region "$AWS_REGION" \
  --query "StackEvents[?contains(ResourceStatus, 'FAILED')].[Timestamp,LogicalResourceId,ResourceType,ResourceStatus,ResourceStatusReason]" \
  --output table
```

### 10. New-conversation handoff prompt

Start a new conversation with the repository attached and send:

```text
Please read docs/operations/aws-deployment-runbook.md and deploy/aws/README.md
completely before taking action. Continue the StockPulse AWS deployment from
the checkpoint dated 2026-09-10. ECR images, stockpulse-network, and
stockpulse-database are deployed in us-west-2. First help me verify that the
database stack is CREATE_COMPLETE and review its output keys without revealing
secret values. Then continue section 7: securely create the application
database URL secret and build the ECS runtime foundation. Keep all schedules
disabled, do not run a paid Apify collection without asking me, do not modify
the working Google Cloud deployment, and explain each step for interview prep.
```

## 简体中文

### 1. 用途与完成标准

这是 AWS 并行部署的恢复与交接事实来源。它记录已经部署的内容、每项服务的
原因、验证方法、剩余工作，以及未来 Codex 新对话应该从哪里继续。禁止把密码、
Token、临时控制台密码、数据库 URL 或 Secret 实际值写入本文档。

只有满足以下全部条件，AWS 部署才算完整：

- Dashboard 与 pipeline 镜像以不可变方式保存在 ECR；
- 网络与 PostgreSQL 由 CloudFormation 管理；
- Dashboard 作为 ECS Fargate Service 运行在受保护的 ALB 后面；
- pipeline 能作为有严格上限的 ECS Fargate Task 手动成功运行一次；
- 数据库迁移、健康检查、日志和一次端到端验收全部通过；
- CloudWatch 监控和回滚步骤有明确记录；
- 在对应 Google Cloud 采集任务停用前，AWS Scheduler 始终保持关闭。

### 2. 架构与面试解释

| 职责 | AWS 服务 | 原因 |
|---|---|---|
| 不可变容器存储 | Amazon ECR | 将构建产物与运行环境分离，并允许使用 Digest 固定版本 |
| 网络边界 | Amazon VPC | 分离公网应用入口与隔离的数据库子网 |
| Dashboard/API | Amazon ECS on Fargate | 运行现有服务容器，不需要管理 EC2 服务器 |
| 批处理 AI pipeline | 一次性 ECS Fargate Task | 对应现有有界 Cloud Run Job 行为 |
| 关系型数据 | Amazon RDS for PostgreSQL 17 | 复用应用现有 PostgreSQL Repository 契约 |
| 凭据 | AWS Secrets Manager | 防止数据库和 Apify 凭据进入 Git 或 Task Definition |
| Web 入口 | Application Load Balancer | 将经过健康检查的流量路由到 Dashboard Task |
| 身份验证 | ALB 与 Amazon Cognito，或明确批准的仅所有者临时控制 | 防止作品集 Dashboard 匿名公开 |
| 日志与告警 | Amazon CloudWatch | 集中保存应用日志、运行失败和运维信号 |
| 未来计划任务 | Amazon EventBridge Scheduler | 得到切换批准后按受控时间启动 pipeline Task |

面试时的核心故事是可移植性：Google Cloud 和 AWS 复用相同的两个 Dockerfile
与同一份应用代码，云平台专用基础设施单独放在 `deploy/aws/`，应用没有分叉。

### 3. 固定部署标识与安全规则

持续使用以下不含 Secret 的标识：

| 设置 | 值 |
|---|---|
| AWS Region | `us-west-2` |
| Environment | `portfolio` |
| 网络 Stack | `stockpulse-network` |
| 数据库 Stack | `stockpulse-database` |
| Dashboard ECR Repository | `stockpulse-dashboard` |
| Pipeline ECR Repository | `stockpulse-pipeline` |
| 当前部署源码 Commit 的镜像 Tag | `git-bfc030b91fc0` |
| 数据库名 | `stockpulse` |
| 数据库规格 | `db.t4g.micro` |
| 数据库存储 | `20 GiB gp3` |

每次新 CloudShell Session 开始时运行：

```bash
export AWS_REGION=us-west-2
export AWS_DEFAULT_REGION=us-west-2
echo "$AWS_REGION"
aws sts get-caller-identity --query '{Account:Account,Arn:Arn}' --output table
```

ARN 应指向 `stockpulse-admin` IAM User，而不是 Root。此次手动部署不创建 IAM
Access Key。禁止把 Secret 实际值粘贴到对话、截图、Git、Shell History 或
CloudFormation 参数中。

### 4. 已完成工作与证据

以下工作已经完成：

- AWS Root 身份和 `stockpulse-admin` IAM 身份均已设置 MFA。
- `stockpulse-admin` 属于 `stockpulse-admins`。目前仅为引导式作品集构建临时
  使用较宽的 Administrator 权限；资源集合稳定后应改为最小权限。
- ECR Repository `stockpulse-dashboard` 与 `stockpulse-pipeline` 均启用了
  Tag 不可变和 Push 扫描。
- Dashboard 镜像 `git-bfc030b91fc0` 已上传，Digest 为
  `sha256:47d42d2714a1972ba020153b4ef58ec1643261a2c7c6ad7d3dfbba8a2de24807`。
- Pipeline 镜像 `git-bfc030b91fc0` 已上传，Digest 为
  `sha256:10b71cc24adcdd70ed9fa414e45bd68981970644fc51a7b97d526d3e38bb12fc`。
- `deploy/aws/network.yaml` 已部署为 `stockpulse-network`，状态为
  `CREATE_COMPLETE`。
- `deploy/aws/database.yaml` 已部署为 `stockpulse-database`，最终命令显示
  `Successfully created/updated stack`。
- 数据库为 PostgreSQL 17、Single-AZ、加密、不可公网访问、有删除保护，并由
  AWS 自动管理主密码。

继续前运行以下检查：

```bash
aws cloudformation describe-stacks \
  --stack-name stockpulse-database \
  --region "$AWS_REGION" \
  --query 'Stacks[0].{Status:StackStatus,Outputs:Outputs[*].[OutputKey,OutputValue]}' \
  --output table
```

预期状态为 `CREATE_COMPLETE`。预期输出键包括 `DatabaseEndpoint`、
`DatabasePort`、`DatabaseName`、`DatabaseInstanceIdentifier` 和
`MasterSecretArn`。排错时可以分享资源标识，但禁止分享 Secret 实际值。

### 5. 已完成流程：ECR 镜像

同一个应用 Commit 构建了两次，因为 service 和 job 具有不同依赖体积：

```bash
AWS_ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text)"
ECR_HOST="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
IMAGE_TAG="git-bfc030b91fc0"

aws ecr get-login-password --region "$AWS_REGION" \
  | docker login --username AWS --password-stdin "$ECR_HOST"

docker build --file containers/service.Dockerfile \
  --tag "stockpulse-dashboard:${IMAGE_TAG}" .
docker tag "stockpulse-dashboard:${IMAGE_TAG}" \
  "${ECR_HOST}/stockpulse-dashboard:${IMAGE_TAG}"
docker push "${ECR_HOST}/stockpulse-dashboard:${IMAGE_TAG}"

docker build --file containers/job.Dockerfile \
  --tag "stockpulse-pipeline:${IMAGE_TAG}" .
docker tag "stockpulse-pipeline:${IMAGE_TAG}" \
  "${ECR_HOST}/stockpulse-pipeline:${IMAGE_TAG}"
docker push "${ECR_HOST}/stockpulse-pipeline:${IMAGE_TAG}"

docker logout "$ECR_HOST"
```

除非应用代码或 Dockerfile 发生变化，否则不要重复构建这些大型镜像。未来
ECS Task Definition 应固定上面记录的 Digest，而不是依赖可变 Tag。

### 6. 已完成流程：网络与数据库

网络 Stack 创建一个跨两个 Availability Zone 的 VPC、两个公共应用子网、两个
隔离数据库子网、路由以及 `ALB -> ECS:8080 -> RDS:5432` Security Group
信任链。当前没有 NAT Gateway。因此，需要访问公网的 ECS Task 将使用公共应用
子网并分配 Public IP，但其 Security Group 只允许受控的入站流量。

使用以下命令部署了模板：

```bash
aws cloudformation deploy \
  --template-file network.yaml \
  --stack-name stockpulse-network \
  --region "$AWS_REGION" \
  --no-fail-on-empty-changeset

aws cloudformation deploy \
  --template-file database.yaml \
  --stack-name stockpulse-database \
  --region "$AWS_REGION" \
  --parameter-overrides \
    NetworkStackName=stockpulse-network \
    ProjectName=stockpulse \
    EnvironmentName=portfolio \
    DatabaseName=stockpulse \
    DatabaseInstanceClass=db.t4g.micro \
    AllocatedStorageGiB=20 \
  --no-fail-on-empty-changeset
```

第一次创建 RDS 时，`BackupRetentionPeriod: 7` 超出新 AWS Free Plan 限制，
CloudFormation 安全回滚。我们删除了失败 Stack，把模板改为 1 天并再次部署，
第二次成功。这个案例很好地说明：模板语法校验通过，不代表实际服务层面的
账户限制一定允许资源创建。

### 7. 下一个检查点：Secret 与 ECS 运行底座

这就是下次需要开始的阶段。此时不要创建 Scheduler。

1. 使用第 4 节命令确认数据库 Stack。
2. 查看 RDS 托管 Secret 的 Metadata，但不要打印它的值。
3. 创建名为 `stockpulse/portfolio/database-url` 的独立 Secrets Manager Secret，
   保存 `STOCKPULSE_DATABASE_URL` 所需的完整 PostgreSQL URL。构造过程中不能
   Echo 密码，并且要对用户名和密码进行 URL 编码。
4. 创建名为 `stockpulse/portfolio/apify-token` 的 Secret；Token 只能通过
   Secrets Manager 的受保护输入界面填写。
5. 增加并审查下一份 CloudFormation 模板，内容包括：
   - ECS Cluster；
   - Task Execution Role 与 Task Role；
   - Dashboard 与 pipeline CloudWatch Log Group；
   - 使用 Digest 固定版本的 Dashboard 与 pipeline Task Definition；
   - 只允许访问上述两个 Secret ARN 的权限。
6. pipeline Scheduler 继续不存在，Automatic Retry 继续为零。

必要运行配置包括：

```text
STOCKPULSE_ENVIRONMENT=production
STOCKPULSE_DATABASE_BACKEND=postgresql
STOCKPULSE_DATABASE_URL=<from Secrets Manager>
STOCKPULSE_DATABASE_POOL_MIN_SIZE=1
STOCKPULSE_DATABASE_POOL_MAX_SIZE=4
STOCKPULSE_SYMBOL=TSLA
STOCKPULSE_MAX_MESSAGES=5
APIFY_MAX_TOTAL_CHARGE_USD=0.05
```

只有 pipeline Task 可以接收 `APIFY_API_TOKEN`，Dashboard 不能获得该 Token。
AWS 初次验收期间继续关闭 Email。

### 8. 剩余部署阶段

下一个检查点完成后，按顺序完成：

1. **Dashboard 入口：**创建 ALB、Target Group、Listener、所有者批准的身份验证/
   访问控制，以及 Desired Count 为 1 的 ECS Service。
2. **Dashboard 验收：**确认 Target 健康，打开受保护 URL，并验证
   `/api/v1/health`；数据库仍不可公网访问。
3. **数据库初始化：**允许应用启动迁移创建 Schema，然后验证 Schema Version
   和空数据或 Demo Dashboard。
4. **手动 pipeline 验收：**Scheduler 继续关闭，只运行一个 ECS Task，最多
   5 条消息、Actor 最高 `$0.05`、不自动重试。
5. **端到端验证：**检查 ECS Exit Code 0、CloudWatch 日志、数据库记录、
   Dashboard 数据、幂等性和失败行为。
6. **监控：**增加 ECS/ALB Alarm、日志保留期、失败通知和 AWS Budget Alert。
7. **Scheduler 切换：**只有明确停用对应 Google Cloud 采集计划后，才增加
   EventBridge Scheduler，并记录回滚方法。
8. **交付自动化：**手动部署稳定后，再增加 CI 校验与可选的 Digest 镜像发布。

阶段 1–3 完成后网站应该能够访问。手动 pipeline 与运维验收通过后，完整 AWS
部署才算完成。Scheduler 切换是可选项，绝不能让两套云采集同一 Session。

### 9. 恢复、费用与清理规则

- 电脑关机或 CloudShell Session 过期不会停止 AWS 已接受的 CloudFormation、
  RDS、ECS 或镜像 Push；新 Session 需要重新导出环境变量。
- CloudFormation 失败后，先查看 `describe-stack-events`，再决定是否重试。
- `ROLLBACK_COMPLETE` 状态需要先诊断，然后删除，才能重新创建。
- 数据库或 ECS Stack 仍在引用网络输出时，禁止删除 `stockpulse-network`。
- RDS 删除保护用于阻止误删。计划清理时必须先关闭删除保护，并保留 Snapshot。
- ECR、RDS、ALB、Public IPv4、日志、Secrets Manager 和 Fargate 都可能消耗
  Credits；构建期间应检查 Billing 与 Cost Explorer。
- 禁止同时启用 AWS 和 Google Cloud 的采集计划。

通用失败查询：

```bash
aws cloudformation describe-stack-events \
  --stack-name STACK_NAME \
  --region "$AWS_REGION" \
  --query "StackEvents[?contains(ResourceStatus, 'FAILED')].[Timestamp,LogicalResourceId,ResourceType,ResourceStatus,ResourceStatusReason]" \
  --output table
```

### 10. 新对话交接提示词

打开包含本仓库的新对话后，发送：

```text
请先完整阅读 docs/operations/aws-deployment-runbook.md 和
deploy/aws/README.md，再执行任何操作。继续 2026-09-10 检查点后的 StockPulse
AWS 部署：ECR 镜像、stockpulse-network 和 stockpulse-database 已经部署在
us-west-2。先带我验证数据库 Stack 为 CREATE_COMPLETE，并在不暴露 Secret
实际值的情况下检查 Output Key；然后继续第 7 节，安全创建应用数据库 URL
Secret 并搭建 ECS 运行底座。保持所有 Scheduler 关闭；未询问我之前不要运行
付费 Apify 采集；不要改变正在工作的 Google Cloud 部署；每一步都要解释，
帮助我准备面试。
```
