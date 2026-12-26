<p align="right"><a href="postgresql.md"><img src="../assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../../README.zh.md) › [🧭 文档](../README.zh.md) › [🏗️ 系统设计](README.zh.md) › 🗄️ 数据库</sub>

# 🗄️ 数据库

> 💡 **一句话说明**：在我的电脑上，数据存在一个小文件里（SQLite）；在云端，数据存在托管数据库里（PostgreSQL）。对程序其他部分来说，两者用法相同。

StockPulse 保留 SQLite 作为零成本本地后端，并使用 PostgreSQL 作为生产事实来源。线上 Dashboard 通过托管 Cloud Run 集成和有界应用连接池，连接 `stockpulse-production` 中的 Cloud SQL for PostgreSQL 17。

## 当前基础

- PostgreSQL 是可选依赖，普通本地安装仍保持轻量；
- 连接 URL 被视为 Secret，不会出现在配置对象的字符串表示中；
- 连接池硬上限为 10，默认使用 1–4 个连接；
- 连接池默认以关闭状态创建，因此导入配置不会打开网络连接；
- 七个有序迁移与当前 SQLite 模式历史对应；
- PostgreSQL Advisory Transaction Lock 防止两个服务实例并发应用迁移；
- 原生 `TIMESTAMPTZ`、`DATE`、`JSONB`、`BIGINT`、`BOOLEAN`、UUID 和数值类型提供更强生产约束；
- 由更高版本应用创建的数据库会被拒绝，而不是被静默降级；
- Dashboard 读仓库支持就绪、概览指标、稳定消息分页与筛选、话题摘要/历史、异常历史和运行历史/详情；
- GitHub Actions 会在临时 PostgreSQL 17 服务上应用迁移并运行完整共享读写契约；
- PostgreSQL 已实现消息去重、每日统计、版本化情绪指标、话题写入、异常写入和持久运行生命周期。

## 配置

默认设置仍为：

```text
STOCKPULSE_DATABASE_BACKEND=sqlite
```

生产 PostgreSQL 通过运行配置和 Secret Manager 提供以下值，不使用已提交 `.env`：

```text
STOCKPULSE_DATABASE_BACKEND=postgresql
STOCKPULSE_DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/stockpulse
STOCKPULSE_DATABASE_POOL_MIN_SIZE=1
STOCKPULSE_DATABASE_POOL_MAX_SIZE=4
```

生产服务镜像安装 `postgres` 依赖组，普通本地安装仍保持轻量。连接 URL 始终是运行时 Secret，不会写入镜像。

Dashboard 服务和后台命令会在配置后端与 Secret URL 时选择 PostgreSQL。它们在提供服务或处理数据前应用待执行迁移，并在关闭时关闭有界连接池。SQLite 仍是零成本默认值。

## 历史数据迁移

迁移工具仍可用于未来经过批准的 SQLite 来源。首个生产上线期间没有找到本地 `stockpulse.db` 快照，因此该步骤被有意跳过。生产历史从新的流水线运行开始，不得制造占位数据。

不连接或写入 PostgreSQL，只预览来源清单：

```powershell
stockpulse-migrate --source data/stockpulse.db
```

配置 PostgreSQL 运行时 Secret 后，显式应用导入：

```powershell
stockpulse-migrate --source data/stockpulse.db --apply
```

导入器要求 SQLite 模式版本 7，以只读模式读取来源，按外键顺序导入全部六个业务表，并在第二阶段恢复运行重试关系。PostgreSQL 写入与来源主键验证共享一个事务，验证失败会回滚整个尝试。主键冲突会被跳过，因此验证后的重复运行保持幂等。

## 当前生产状态与恢复后续

已完成：

- Cloud SQL PostgreSQL 17 Enterprise、`db-f1-micro`、单区、10 GB SSD；
- 应用数据库 `stockpulse` 和最小权限角色/用户；
- 备份、PITR、删除保护和托管 Cloud Run 连接；
- 数据库 URL Secret 只授权给需要它的服务身份；
- Dashboard PostgreSQL 就绪与线上 UI 验证；
- 通过一次成功有界生产运行验证 Pipeline v3 写入；
- 成功的按需备份 `1787294067917`、每日 `22:00 UTC` 备份、7 天 PITR 和删除保护。

后续：

1. 恢复到独立临时实例并私下验证模式与数据。2026-08-21 尝试在创建实例前被 Cloud SQL API 以 HTTP 403 拒绝，因此该演练被明确暂缓，不能描述为成功；
2. 在正常生产运行中继续验证定时写入、备份健康、存储增长和连接池行为；
3. 未来模式变化不向后兼容时，保持应用与 Job 回滚协调一致。
