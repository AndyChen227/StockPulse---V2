<p align="right"><a href="why-postgresql.md"><img src="../assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../../README.zh.md) › [🧭 文档](../README.zh.md) › [🏗️ 系统设计](README.zh.md) › ⚖️ 为什么选择 PostgreSQL</sub>

# ⚖️ 为什么选择 PostgreSQL

> 💡 **一句话说明**：一次重要决定的记录：云端用哪种数据库、还考虑过哪些方案、为什么没有选它们。

- 状态：已接受，并已在 V1 生产环境实现
- 日期：2026-08-16
- 范围：首次 Google Cloud 上线

> 实施记录（2026-08-21）：Cloud SQL for PostgreSQL 17 已成为 Dashboard 与
> Pipeline v3 共享的生产事实来源。自动备份、7 天 PITR、删除保护和一次按需
> 验收备份均已启用。独立恢复到新实例的演练在创建资源前收到 HTTP 403，因此
> 被明确暂缓。

## 背景

StockPulse 需要一个可由 Cloud Run Job 和 Cloud Run 服务共享的持久事实来源。Cloud Run 可写容器文件系统不会在实例停止后持久保存，因此本地 SQLite 文件不能作为生产数据库（见 [Cloud Run 容器运行契约](https://docs.cloud.google.com/run/docs/container-contract)）。

产品必须支持：

- 按 Stocktwits 消息 ID 进行幂等写入；
- 原子化的采集、分析、指标和运行状态更新；
- 日期范围图表与每日聚合；
- 结合日期、来源标签、AI 标签、置信度、话题和分析版本的消息分页筛选；
- 消息、运行、指标、分析版本、话题和异常之间的关系；
- 模式迁移、备份、恢复测试和可审计运维历史；
- Cloud Run 服务与 Cloud Run Job 共同访问。

初始负载很小：每天一到两次 TSLA 采集和低流量认证 Dashboard。可预测行为与迁移安全比极端横向扩展更重要。

## 决策

使用 **Cloud SQL for PostgreSQL** 作为生产事实来源。

保留 SQLite 作为零成本本地开发和测试后端。在云迁移前把应用逻辑移到仓库接口之后，让领域工作流不直接依赖 SQLite SQL 或连接处理。

Cloud Run 使用受支持的 Cloud SQL 集成和具备 Cloud SQL Client 角色的专用服务账号连接。由于每个扩展后的服务或 Job 实例都可能打开数据库连接，必须使用小型有界连接池（见 [Cloud Run 连接 Cloud SQL 指南](https://docs.cloud.google.com/sql/docs/postgres/connect-run)）。

## PostgreSQL 为什么适合 StockPulse

1. 当前数据天然是消息、每日指标和运行记录等关系结构；
2. SQL 适合 Dashboard 聚合、灵活筛选、稳定游标分页、Join 和未来异常重放；
3. PostgreSQL 可以直接承接现有 SQLite 模式与测试；
4. Cloud SQL 提供标准 PostgreSQL 连接、导入导出、自动与按需备份、时间点恢复、加密、监控和 Cloud Run 集成（见 [Cloud SQL PostgreSQL 功能](https://docs.cloud.google.com/sql/docs/postgres/features)）；
5. 关系模式为长期历史提供明确约束和迁移。

## 曾考虑的替代方案

### Firestore Standard edition

Firestore 是 Serverless 文档数据库，对非常小的固定键读取负载有吸引力。但其计费涉及文档操作、索引读取、存储、网络和备份能力，使用前必须以当时官方价格为准（见 [Firestore 计费](https://firebase.google.com/docs/firestore/pricing)）。

未选择它的原因是 StockPulse 需要不断演进的组合筛选、排序、聚合和关联记录。Firestore 查询依赖索引，复合范围与排序往往需要人工管理组合索引（见 [Firestore 索引概览](https://firebase.google.com/docs/firestore/query-data/index-overview)）。这会把关系与聚合复杂度转移到反规范化文档、重复写入和索引规划中。

如果未来证据表明产品主要是固定键文档读取，而 Cloud SQL 成本底线无法接受，可以重新评估 Firestore。

### Cloud Run 文件系统上的 SQLite

生产环境拒绝此方案，因为 Cloud Run 容器文件系统不会在实例停止后持久化，也无法安全地成为独立扩展服务和 Job 的共享可写数据库。

### Cloud Storage 中的 SQLite 文件

拒绝此方案，因为对象存储不是支持并发 SQLite 访问的事务共享文件系统。它可用于导出快照与备份，但不能作为在线数据库。

### AlloyDB

首个版本拒绝此方案，因为其规模和运维特征超过本项目的小负载。只有实测需求超过 Cloud SQL 时才重新考虑。

## 成本与安全护栏

Cloud SQL 按配置的 CPU、内存、存储与网络计费（见 [Cloud SQL 价格](https://cloud.google.com/sql/pricing)）。与可缩容到零的 Cloud
Run 服务不同，数据库带来持续成本底线。

因此：

- 任何 Cloud SQL 实例都需要所有者明确批准；
- 数据库与 Cloud Run 服务和 Job 选择同一区域，以降低延迟和不必要网络费用；
- 从能够通过实测负载的最小非 HA 配置开始；
- 未批准需求和月度影响前，不启用 HA、副本或延长保留；
- 持续运行前配置 Google Cloud 预算与提醒；
- 在运行手册记录 edition、机器、存储、备份保留和月度估算；
- 只有额外固定成本获批时才维护独立开发与生产数据库。

## 备份与恢复策略

首次生产版本：

- 启用自动备份与时间点恢复；
- 根据存储成本和恢复需求选择保留期；
- 每次破坏性迁移前创建按需备份；
- 上线后及重大模式变化后测试恢复；
- 按文档化计划导出可移植逻辑备份。

Cloud SQL 支持自动与按需备份和时间点恢复，保留期可配置（见 [Cloud SQL 备份 FAQ](https://docs.cloud.google.com/sql/docs/postgres/faq)）。

V1 已启用自动备份、PITR、删除保护与按需验收备份；独立新实例恢复演练仍是明确暂缓的后续项，不能标记为成功。

## 从 SQLite 迁移的路径

1. 为消息、分析、每日指标和运行引入仓库协议；
2. 保留 SQLite 实现供本地开发与单元测试；
3. 增加 PostgreSQL 实现和等价契约测试；
4. 用有序迁移表达模式变化；生产模式不能只依赖 `CREATE TABLE IF NOT EXISTS`；
5. 按确定性主键顺序读取 SQLite；
6. 在有界事务中幂等导入 PostgreSQL；
7. 验证行数、主键、Null、时间戳、分析版本、每日聚合和运行总数；
8. 在 PostgreSQL 环境中运行 API；
9. 如存在获批来源，保留最终只读 SQLite 快照并协调切换服务与 Job；
10. 回滚窗口结束前保持来源快照只读。

V1 实际没有找到本地 SQLite 快照，因此导入被明确判定为不适用，没有制造占位历史。

## 后果

正面后果：

- Dashboard 查询清晰且可扩展；
- 当前关系数据自然映射到生产；
- 迁移与约束可以显式测试；
- 备份、恢复和 Cloud Run 连接都有受支持的托管路径。

权衡：

- 即使 Dashboard 流量很低，数据库仍有月度成本；
- 连接池和 Cloud SQL IAM 必须谨慎配置；
- SQLite 与 PostgreSQL 行为可能不同，因此必须共享仓库契约测试；
- 配置、备份保留和生产规格仍需要人工批准。

## 重新评估条件

以下情况应重新评估本决策：

- 已批准月度预算无法支持最小可接受 Cloud SQL 配置；
- 查询稳定为简单文档读取，几乎没有关系聚合；
- 实测规模或可用性要求超过当前 Cloud SQL 配置；
- Google Cloud 相关价格或产品能力发生重大变化。
