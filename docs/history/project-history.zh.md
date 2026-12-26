<p align="right"><a href="project-history.md"><img src="../assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../../README.zh.md) › [🧭 文档](../README.zh.md) › [📅 项目历程](README.zh.md) › 📅 项目历程</sub>

# 📅 项目历程

> 💡 **一句话说明**：按时间顺序记录做了什么，每项改动都有链接。

> 快照日期：2026-08-28；范围：截至 PR #34 的已合并工作、V1 生产验收、运维后续与 V1.1 样本说明更新

2026-09-06 源码里程碑：已实现链接发布记录中的信号正确性与解释改进，未执行生产部署。

## 1. 项目为什么存在

StockPulse 最初是一个小型 TSLA 情绪实验，现在已经发展为正在生产环境运行的云端监测产品。它的目标是：以明确上限采集 Stocktwits 讨论，可靠保存历史，使用可复现的方式分析情绪和话题，检测异常变化，并在成熟的 Dashboard 中展示可理解的证据。

产品范围有意保持克制：一个股票代码、一个讨论来源、受控的采集频率、不交易、不预测股价。这样在扩大范围前，成本、评估范围和故障行为都可以被充分理解。

## 2. 当前里程碑

仓库已经完成 V1 工程与生产上线流程：

- 使用 SQLite 的本地端到端应用可以运行。
- Dashboard 和只读 API 可以读取完整历史。
- PostgreSQL 生产读写、模式迁移和 SQLite 导入已经实现。
- Web 服务与 AI 流水线容器均在 CI 中验证。
- 生产配置不完整时会安全地提前失败。
- 部署模板完全离线渲染，并拒绝可变或不安全的输入。
- 已编码工作日美东 09:15 与 18:00 两个时间计划。
- 项目、成本控制、IAM、Secret、Artifact Registry 和 Cloud SQL 基础设施已在 `us-west1` 配置完成。
- Dashboard 已在 Cloud Run 上线，并配置直接 IAP 和托管 Cloud SQL 连接。
- 因未找到本地快照，历史 SQLite 迁移已跳过。
- Pipeline v3 已使用不可变摘要部署，并完成一次五条消息的生产运行。
- 每日摘要、异常 TEST、失败 TEST Gmail 通知和持久化去重已验证。
- 两个不自动重试的工作日 Scheduler 已完成端到端验证。
- Cloud Monitoring 已提供独立的 Job 错误邮件告警。
- 每日备份、7 天 PITR、删除保护和成功的按需验收备份均已启用。

项目已经达到 **V1 运维验收**。唯一记录的例外是 Cloud SQL 独立恢复演练：2026-08-21 的尝试在创建实例前收到 HTTP 403，因此明确暂缓。

## 3. 里程碑时间线

| PR | 里程碑 | 交付成果 |
|---:|---|---|
| [#1](https://github.com/AndyChen227/StockPulse/pull/1) | Python 基础 | 包结构、配置、SQLite、CLI、测试和 Python CI |
| [#2](https://github.com/AndyChen227/StockPulse/pull/2) | 数据采集 | 带成本上限的 Apify 采集、校验、原始快照、去重和明确付费边界 |
| [#3](https://github.com/AndyChen227/StockPulse/pull/3) | 情绪分析 | 本地 AI 适配器、置信度、版本化分析和安全重分析 |
| [#4](https://github.com/AndyChen227/StockPulse/pull/4) | 产品方向 | Dashboard 要求、Google Cloud 目标、分阶段计划和文档规则 |
| [#5](https://github.com/AndyChen227/StockPulse/pull/5) | 运行历史 | 持久化采集/分析运行记录与每日指标 |
| [#6](https://github.com/AndyChen227/StockPulse/pull/6) | 存储契约 | 模式版本、严格校验、重试关系、部分成功状态、外部 ID 和仓库抽象 |
| [#7](https://github.com/AndyChen227/StockPulse/pull/7) | 评估基线 | 可复现的 36 条金融方向基准和基线指标 |
| [#8](https://github.com/AndyChen227/StockPulse/pull/8) | 模型对比 | 对比 FinBERT；依据记录结果保留固定版本 Twitter-RoBERTa |
| [#9](https://github.com/AndyChen227/StockPulse/pull/9) | 话题分析 | 版本化、可解释、多标签 TSLA 话题体系和代表消息排序 |
| [#10](https://github.com/AndyChen227/StockPulse/pull/10) | 话题历史 | 每日话题数量、情绪分布、强度、置信度和日期筛选 |
| [#11](https://github.com/AndyChen227/StockPulse/pull/11) | 异常基线 | 28 天滚动中位数检测器，包含最少历史和最少讨论量保护 |
| [#12](https://github.com/AndyChen227/StockPulse/pull/12) | 话题变化证据 | 在异常解释中加入话题占比变化和代表消息证据 |
| [#13](https://github.com/AndyChen227/StockPulse/pull/13) | Dashboard API | 健康、就绪、概览、指标、话题、异常和运行历史接口 |
| [#14](https://github.com/AndyChen227/StockPulse/pull/14) | 消息浏览 API | 游标分页、搜索、筛选、来源链接、AI 元数据和话题分配 |
| [#15](https://github.com/AndyChen227/StockPulse/pull/15) | API 完成 | 稳定封装、校验错误、运行详情、分页边界和契约测试 |
| [#16](https://github.com/AndyChen227/StockPulse/pull/16) | 初始 Dashboard | 响应式概览、趋势、消息、运行历史及加载/空数据/错误状态 |
| [#17](https://github.com/AndyChen227/StockPulse/pull/17) | 视觉优化 | 更宽的响应式布局、视觉层次、新配色和兼容减少动态效果的动画 |
| [#18](https://github.com/AndyChen227/StockPulse/pull/18) | 服务容器 | Cloud Run 兼容镜像、健康行为、非 root 运行和 CI 冒烟测试 |
| [#19](https://github.com/AndyChen227/StockPulse/pull/19) | PostgreSQL 基础 | Cloud SQL 决策、Secret 配置、受控连接池和有序模式迁移 |
| [#20](https://github.com/AndyChen227/StockPulse/pull/20) | PostgreSQL 读取 | Dashboard 所需 PostgreSQL 读取及共享行为契约 |
| [#21](https://github.com/AndyChen227/StockPulse/pull/21) | PostgreSQL 写入 | 消息、运行、分析、话题、指标和异常的事务写入 |
| [#22](https://github.com/AndyChen227/StockPulse/pull/22) | 生产镜像 | 服务容器加入 PostgreSQL 运行时并验证生产数据库配置 |
| [#23](https://github.com/AndyChen227/StockPulse/pull/23) | 数据迁移 | 可预览、幂等的 SQLite 到 PostgreSQL 迁移，恢复重试关系并校验源键 |
| [#24](https://github.com/AndyChen227/StockPulse/pull/24) | 受保护操作 | 有界采集请求、确认语义、幂等边界和默认禁用行为 |
| [#25](https://github.com/AndyChen227/StockPulse/pull/25) | 上线架构 | 区域、IAP、IAM、Cloud SQL、成本、备份、发布、回滚和赠金额度说明 |
| [#26](https://github.com/AndyChen227/StockPulse/pull/26) | 每日流水线 Job | 从采集到异常检测的幂等命令和独立固定模型 Job 镜像 |
| [#27](https://github.com/AndyChen227/StockPulse/pull/27) | 生产预检 | 服务/Job 配置校验、安全诊断，并保持本地 SQLite 兼容 |
| [#28](https://github.com/AndyChen227/StockPulse/pull/28) | 部署契约 | Cloud Run 模板、离线渲染、不可变摘要、数字 Secret、校验和与批准门槛 |
| [#29](https://github.com/AndyChen227/StockPulse/pull/29) | 每日两次计划 | 工作日美东 09:15 与 18:00 两个独立、不重试的 Scheduler 契约 |
| [#30](https://github.com/AndyChen227/StockPulse/pull/30) | 文档更新 | 重建英语在前的双语 README、项目计划、项目历程和文档导航 |
| [#31](https://github.com/AndyChen227/StockPulse/pull/31) | 仓库导航 | 增加文件地图和目录说明；后续布局修复会删除冲突的 `.github/README.md` |
| [#32](https://github.com/AndyChen227/StockPulse/pull/32) | 仓库整理 | 恢复产品 README，归类配置与容器文件，更新所有运行引用，并加入布局回归测试 |
| [#33](https://github.com/AndyChen227/StockPulse/pull/33) | 文档整理 | 按产品、架构、分析、运维、参考和决策领域整理文档 |
| [#34](https://github.com/AndyChen227/StockPulse/pull/34) | Dashboard 重构 | 交付 TSLA 遥测风格的生产 Dashboard 视觉系统 |
| [`48bfb15`](https://github.com/AndyChen227/StockPulse/commit/48bfb15) | 生产部署记录 | 记录已上线 Dashboard、Google Cloud 基础设施、跳过的 SQLite 迁移和待完成的 Job/Scheduler |
| [`762d487`](https://github.com/AndyChen227/StockPulse/commit/762d487) | V1 生产验收 | 记录 Pipeline v3、Gmail 与 Scheduler 验证、兼容 Dashboard 版本、不可变制品、备份证据和临时 readiness 事故 |
| [`e3986e9`](https://github.com/AndyChen227/StockPulse/commit/e3986e9) | 运维收尾 | 记录独立 Cloud Monitoring 失败告警和明确暂缓的独立恢复演练 |
| [`fde13dc`](https://github.com/AndyChen227/StockPulse/commit/fde13dc4e3a2451d31ebdde6f00710051de95891) | V1.1 有界样本解释 | 在不增加采集费用的前提下，增加真实样本状态、Morning/Evening 时段上下文、有界样本 Dashboard/邮件措辞，以及基于实质状态的异常通知去重 |

## 4. 当前端到端能力

### 现在可以运行的本地流程

1. 加载配置并打开或迁移 SQLite。
2. 在用户明确要求时，启动一次带成本上限的 Apify Actor。
3. 校验记录、统一 UTC 时间、拒绝无效数据并按 `messageId` 去重。
4. 保存原始消息和运行记录。
5. 分析尚未使用当前固定版本处理的记录。
6. 分配版本化话题并计算代表消息分数。
7. 计算每日情绪、讨论量、置信度和话题指标。
8. 使用版本化历史异常基线评估当天数据。
9. 通过 API 和 Dashboard 读取全部结果。

单独打开 Dashboard 是安全的：加载页面、刷新、搜索和筛选都不会调用 Apify。

### 现在可以运行的 CI 流程

每次变更检查五个方面：Python 3.11、Python 3.12、Dashboard 服务容器、固定模型流水线 Job 容器，以及 PostgreSQL 集成行为。

完成 2026-08-28 的 V1.1 信号解释升级后，本地基线共运行 151 项测试：143 项通过，8 项 PostgreSQL 集成测试按设计在本地跳过，并由 CI 使用 PostgreSQL 17 执行。

### 已投入生产的云端流程

生产项目及配套资源已经上线。Dashboard 与 Pipeline v3 均由不可变镜像摘要固定，Cloud SQL 是线上事实来源，Gmail 通知和两个 Scheduler 已验证，独立 Cloud Monitoring 策略覆盖 Cloud Run Job 错误。Secret 值仍保留在 Git 之外。因为没有可用的本地源快照，本次没有执行 SQLite 生产导入。

## 5. 主要工程决策

### 成本是产品要求

首版仅 TSLA、默认最多 5 条、Actor 超时 60 秒、每次记录上限 0.05 美元、付费采集不自动重试、服务缩容到零、初期最多一个实例、使用小型单区数据库，并设置每月 20 美元预算提醒。

### 结果必须可复现

情绪、话题和异常均保留版本；模型 revision、置信度阈值和检测参数都进入分析版本，避免相同名称在不同时间代表不同逻辑。

### 历史本身就是产品

运行状态、时间、限制、计数、错误、重试关系和 Apify ID 都会持久化。历史不仅用于图表，也用于故障诊断、重复预防和异常重放。

### Web 与批处理分离

轻量 Web 服务不加载 AI 模型；独立 Job 镜像执行完整流水线，并使用更少、更明确的 Secret 权限。读取 Dashboard 与付费采集因而保持不同风险边界。

### 破坏性或付费行为默认关闭

浏览器采集按钮保持锁定；生产配置拒绝不完整设置、可变镜像、无版本 Secret、项目不匹配和未批准渲染。涉及费用、数据或基础设施的行为都需要显式入口。

## 6. 验证证据

| 领域 | 证据 |
|---|---|
| 情绪 | 36 条平衡的合成金融方向样本；保留基线准确率 88.9%、Macro F1 89.2%；属于临时基线，不是生产验收 |
| 存储 | SQLite/PostgreSQL 有序迁移、后端契约测试、幂等导入和源键校验 |
| API | 响应模型、稳定错误格式、筛选、分页、就绪和操作边界测试 |
| UI | 桌面/平板/手机布局、键盘焦点、减少动态效果支持和完整非正常状态 |
| 容器 | 服务健康冒烟测试，以及固定模型 Job 加载/推理冒烟测试 |
| 部署 | 离线渲染、manifest 校验和、不可变摘要、数字 Secret 版本和区域/项目/时间校验 |
| CI | Python 3.11、Python 3.12、服务镜像、Job 镜像和 PostgreSQL 检查 |

## 7. 已知限制与技术债

1. 情绪基准现已包含 150 条平衡的合成样例，并按 105/45 划分开发集和保留集；在生产验收前仍需第二人复核和安全改写的真实消息模式。
2. 话题体系和代表消息排序需要真实消息的人工标注评估。
3. 异常阈值需要在积累足够的每日两次真实历史后校准。
4. 当前记录配置的 Apify 成本上限，但尚未回收实际结算成本。
5. 原始 JSON 快照目前是本地文件，云端长期归档尚未定义。
6. 浏览器采集仍需要 IAP 身份验证、CSRF、防重复执行和 Cloud Run Jobs 调度器。
7. 通知投递已经实现，后续需要随每日两次真实历史积累观察并调整信号。
8. 首版共享核心 Cloud SQL 没有 SLA，并且有意选择非高可用。
9. Cloud SQL 独立恢复演练在创建目标实例前收到 HTTP 403，仍需完成私下恢复验证；回滚流程和备份/PITR 控制已经记录。
10. 股价相关性、更多股票和更多社交来源不属于 V1。

## 8. 已批准的云端方案

- 区域：`us-west1`
- 认证：Cloud Run 直接使用 IAP，仅允许所有者账号
- 服务：按请求计费，最小实例 0、最大实例 1
- 数据库：Cloud SQL PostgreSQL 17、`db-f1-micro`、单区、非高可用
- 恢复：每日备份、7 天时间点恢复、删除保护、成功的按需备份；独立恢复演练暂缓
- 时间：工作日美东 09:15 与 18:00，两个任务、不重试
- 预算：每月 20 美元，在 50%、80%、100% 提醒
- 赠金：已确认并关联 300 美元 Google Cloud 试用额度
- 首版：Dashboard 手动采集继续锁定

## 9. V1 后续工作

1. 完成并验证恢复到独立临时 Cloud SQL 实例的演练。
2. 使用有代表性的历史校准异常和通知阈值。
3. 为情绪和话题评估增加第二人复核及安全改写的真实消息证据。
4. 决定 Apify 原始快照是否需要云端长期归档。
5. 在 IAP 身份传递、CSRF、分布式幂等和 Job 调度完成前，继续锁定 Dashboard 手动采集。

## 10. V1.1 信号解释记录 — 2026-08-28

由于提高每次采集的 5 条上限会消耗有限的 Apify 免费额度，所有者决定暂时不扩大采集量。首轮零新增费用的 P0 升级因此聚焦于从现有数据中提供更可信的解释：

- Dashboard、图表、邮件和提醒将消息数量明确称为有界样本，不再暗示是平台整体讨论量。
- 每日指标提供从无数据到完整 10 条有界日样本的四级样本状态。
- API 运行记录根据现有时间戳推导美东 Morning/Evening 采集时段，无需数据库迁移或付费采集。
- 异常通知键包含实质信号状态摘要；相同结果继续抑制，晚间评估发生变化时可在上午提醒后发送更新。
- API、Dashboard、产品计划、README 和项目历史均以英文优先、完整双语方式记录该行为和成本边界。

验证共运行 151 项本地测试：143 项通过，8 项 PostgreSQL 集成测试按设计在本地跳过。完整 V1.1 源码最终以提交 `13361ce` 进入 `main`，并于 2026-09-02 部署到生产。Cloud Build 生成了 Dashboard 与 Pipeline 的不可变镜像；Dashboard revision 通过直接 IAP 浏览器验证，一次五条消息的有界 Pipeline execution 成功完成，且 Cloud Run 没有 Error 级日志。现有资源、计划、重试与采集成本边界均保持不变。

## 11. V1.2 情绪基准扩展 — 2026-09-03

金融方向基准从 36 条扩展到 150 条平衡合成样例，其中 105 条为开发集、45 条为保留集。V2 将金融主题、语言难点、难度和数据用途分别记录。评估运行器现在会输出各切片准确率与 Bullish/Bearish 严重方向反转，同时兼容 V1，并能在非 UTF-8
Windows 终端安全打印包含 Emoji 的报告。

在开发集上，固定的 Twitter-RoBERTa 达到 76.2% Accuracy、76.1% Macro F1，严重方向反转 4 次；固定的 ProsusAI FinBERT 为 61.0%、61.2%，方向反转 13 次，而且平均置信度更高。Twitter-RoBERTa 因此继续作为实验基线。45 条保留样例没有运行；生产模型、云资源、采集计划和成本边界均未改变。
