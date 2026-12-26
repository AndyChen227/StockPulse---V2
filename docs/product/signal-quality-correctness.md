# Signal correctness update / 信号正确性更新

[English](#english) · [简体中文](#简体中文)

# English

## Release status — 2026-09-06

This is a source update on top of main `bfc030b`. The recorded production release
remains V1.1 (2026-09-02); these changes have not been deployed. No model replacement,
paid collection, schedule, cloud sizing, secret or infrastructure change is included.
The sentiment model and its analysis version remain unchanged; the topic taxonomy is
`1:tsla-keywords-2026-09` and the detector starts with `2:bounded-sample-median`.
Database schema remains version 7 on both backends.

## Correctness and interpretation

Anomaly fingerprints now include the eligible metric inputs, their update timestamps,
and relevant topic aggregates. Changed same-day inputs create separate snapshots;
replaying unchanged inputs is idempotent. Latest reads order by metric date, creation
time and fingerprint. Morning results no longer prevent evening results from being stored.
Existing V1 results remain intact; the default API reads only the current detector.
Replaying final daily aggregates cannot recover missing historical morning snapshots.

All rules require at least five current messages. Smaller samples are
`insufficient_sample`, not normal. Eligible history must contain at least seven prior
days in the same sample band (5–9 or 10+), within 28 calendar days. This is a sample-band
comparison, not proof of matched morning/evening sessions or statistical confidence.
True session comparison requires session-level historical inputs and remains open.
`volume_spike` is disabled: bounded collection counts are not platform discussion activity.
The numeric sample-count ratio remains descriptive. Sentiment and topic thresholds remain
0.35 and 0.25 pending real-data calibration; two analytical signals produce high severity.

The topic vocabulary adds explicit plural forms without relaxing word boundaries.
Representative selection skips duplicate normalized bodies and repeated known authors;
this is basic diversity filtering, not semantic deduplication or credibility verification.

## Dashboard, API and email

History range uses UTC dates and applies to trends, topic counts, messages, evaluations
and runs. The overview remains explicitly latest/all-history. `/api/v1/topics` and
`/api/v1/anomalies` accept inclusive start/end dates. Topic mean scores are weighted by
assignment count across the chosen days. Evaluations expose sample status and thresholds.

The evidence card shows evaluation ID/time, baseline dates and values, thresholds and
up to three related messages. These are current stored messages for the evaluation date,
not an immutable snapshot of the original contributing messages. Source links remain
HTTPS-only and all external text is escaped. Run timestamps open a read-only detail panel.
Older in-flight requests cannot overwrite newer range/filter results.

Collection freshness is independent of database readiness: last successful pipeline,
next weekday slot and overdue status use America/New_York with DST and a 30-minute grace.
The schedule does not exclude exchange holidays. Success does not guarantee new messages.
No browser-triggered collection or email action is enabled. Alert text and HTML include
the evaluation ID. Sentiment display cutoffs agree between Dashboard and email.

## Offline quality workflow

Keep real exports and annotations outside tracked files. With `src` on PYTHONPATH:

```powershell
python -m stockpulse.quality_review prepare-review --input data/messages-export.json --output data/review-draft.json
python -m stockpulse.quality_review replay --input data/history-export.json --output data/calibration-report.json
python -m stockpulse.evaluation --split development
```

Message input is an array or API `data` envelope containing `message_id`, `body`,
`created_at`. Review rows deliberately leave labels, topics, ambiguity, reviewers and
rationale unreviewed; a second person must review disputed cases. Machine predictions
are omitted from the draft to reduce anchoring. These drafts are not evaluation datasets.

Replay input is an object with `metrics` (one row per date, one analysis version),
optional `topic_metrics` and `topic_version`. Metrics require `stat_date`,
`analysis_version`, `analyzed_count`, `sentiment_score`; keep `updated_at` when available.
Topic rows require `stat_date`, `topic`, `message_count`. Export these from existing
read-only API responses; this tool does not retrieve production data or call Apify.
It reports candidate thresholds 0.35/0.50/0.65, eligible days, alert rates and snapshots.
It does not choose a threshold or claim precision/recall without human event labels.
Output files must be new; input and existing reviews are never overwritten.

V2 sentiment evaluation defaults to development; explicit `--split held_out` or
`--split all` is required to include held-out examples. Unsplit V1 datasets retain
their full-dataset default. The held-out split was not evaluated for this release.

## Validation and rollout

Local validation: 173 Python tests, 164 passed and 9 PostgreSQL cases skipped; desktop 1440px/mobile 390px browser checks passed. PostgreSQL and container validation are delegated to CI, not claimed as locally executed.

Regression coverage includes same-day normal→anomaly→normal snapshots, repeated replay,
sample gating, comparable history, date filters, plural forms, representative diversity,
schedule/DST and default held-out exclusion. The shared repository snapshot contract
runs on SQLite locally and PostgreSQL in CI. Browser checks cover desktop/mobile,
range requests, detail panels and empty/error states. CI additionally exercises real
offline model inference in the Job image; local mock tests do not establish model quality.

Before deployment, run the complete suite and CI, rebuild both images, and review
immutable digests. Populate the new topic version through bounded analysis of existing
messages, then replay the new detector without collection. Verify remaining topic backlog
is zero before interpreting topic-based results. Keep the service and Job configuration
aligned. During transition the current-version topic/evaluation views can be empty;
old versions are retained. No database migration is needed. Rollback uses the previous
service/Job image pair and retained old-version results.

Production verification, real-message review/calibration, immutable source-evidence
snapshots, true session comparisons, actual Apify spend ingestion and durable raw snapshot
archival remain open. The recorded maxScale 20 versus approved 1 drift and the deferred
Cloud SQL restore drill need separately reviewed operational actions; neither is fixed here.

# 简体中文

## 发布状态 — 2026-09-06

本次是在 main `bfc030b` 上完成的源码更新。已记录的生产版本仍为 2026-09-02
上线的 V1.1，本次改动尚未部署。不包含模型替换、付费采集、调度、云规格、Secret
或基础设施变更。情绪模型及分析版本保持不变；话题版本更新为
`1:tsla-keywords-2026-09`，检测器版本以 `2:bounded-sample-median` 开头。
两个数据库后端的模式版本仍为 7。

## 正确性与解释口径

异常指纹现在包含符合条件的指标输入、更新时间与相关话题聚合。同一天输入发生变化时
保存不同快照；相同输入重放保持幂等。最新结果按指标日期、创建时间、指纹排序。
早间结果不会阻止晚间结果入库。旧版结果保留，默认 API 只读取当前检测器。
使用最终每日聚合重放，无法恢复此前没有保存的早间快照。

所有规则统一要求当前至少五条消息；不足时为 `insufficient_sample`，不能称为正常。
基线要求此前 28 个日历日内，至少七天属于同一样本档位（5–9 或 10+）。这只是按
样本完整度比较，不等于真实早晚时段匹配，也不证明统计置信度。真正按时段比较需要
时段级历史输入，仍待完成。停用 `volume_spike`：有限采样条数不能代表平台讨论活跃度。
样本数量比保留为描述信息。情绪、话题阈值仍为 0.35、0.25，等待真实数据校准；
两个分析信号同时触发时才为高严重度。

话题词表补充明确复数词形，保留单词边界。代表消息会过滤规范化后重复文本及重复的
已知作者；这只是基础多样性处理，不是语义去重或可信度验证。

## 看板、API 与邮件

历史范围按 UTC 日期解释，作用于趋势、话题数量、消息、评估和运行记录。
概览明确保持最新／全部历史口径。`/api/v1/topics`、`/api/v1/anomalies` 支持包含端点
的起止日期。话题平均分按所选日期的分配数量加权。评估响应增加样本状态与阈值。

证据卡展示评估编号和时间、基线日期和值、阈值与最多三条相关原文。原文是评估日期下
当前保存的消息，并非原始参与计算消息的不可变快照。外链仅允许 HTTPS，外部文本
经过转义。点击运行时间可打开只读详情面板。旧请求不能覆盖较新的范围或筛选结果。

采集新鲜度与数据库就绪状态分开：按 America/New_York、夏令时和 30 分钟宽限期
计算最近成功流水线、下次工作日计划和逾期状态。调度不排除交易所节假日。
运行成功不保证出现新消息。浏览器不会触发采集或邮件。异常邮件的文本和 HTML
均包含评估编号。看板与邮件的情绪展示分界保持一致。

## 离线质量工作流

真实导出与标注必须保存在未跟踪目录。将 `src` 加入 PYTHONPATH 后运行：

```powershell
python -m stockpulse.quality_review prepare-review --input data/messages-export.json --output data/review-draft.json
python -m stockpulse.quality_review replay --input data/history-export.json --output data/calibration-report.json
python -m stockpulse.evaluation --split development
```

消息输入是数组或 API `data` 包装，包含 `message_id`、`body`、`created_at`。
草稿中的方向、话题、歧义、复核人员与理由均保持待审；争议案例需要第二人复核。
草稿不显示模型预测，以降低先入为主的影响。草稿不能直接作为已完成的评估集。

重放输入对象包含 `metrics`（每天一行且属于同一分析版本），可选 `topic_metrics`
和 `topic_version`。指标必需字段为 `stat_date`、`analysis_version`、`analyzed_count`、
`sentiment_score`；有 `updated_at` 时应保留。话题行包含 `stat_date`、`topic`、
`message_count`。输入来自已有只读 API 导出，工具不获取生产数据、不调用 Apify。
报告比较 0.35／0.50／0.65 阈值，提供可评估天数、触发率与快照；没有人工事件标签时
不会选择阈值或宣称精确率、召回率。输出路径必须为新文件，不覆盖输入或已有复核。

V2 情绪评估默认使用开发集；只有显式 `--split held_out` 或 `--split all` 才会包含
保留集。没有 split 的 V1 数据保持全量默认。本次未运行保留集评估。

## 验证与上线

本地验证：173 项 Python 测试，164 项通过、9 项 PostgreSQL 用例跳过；1440px 桌面／390px 手机浏览器验证通过。PostgreSQL 和容器验证由 CI 执行，不宣称已在本地执行。

回归覆盖同日正常→异常→正常快照、重复重放、样本门槛、可比历史、日期筛选、复数词形、
代表消息多样性、调度／夏令时和默认排除保留集。共享仓库快照契约在本地 SQLite 和
CI PostgreSQL 上执行。浏览器检查覆盖桌面／移动端、日期请求、详情及空／错误状态。
CI 额外执行 Job 镜像的真实离线模型推理；本地模拟测试不能证明模型质量。

部署前完成测试与 CI、构建两个镜像并审查不可变 digest。通过有界分析已有消息填充
新版话题，再重放新版异常检测，不触发采集。解读话题结果前确认待处理话题数量为零。
服务和 Job 配置保持一致。切换期间当前版本的话题／评估可能为空；旧结果继续保留。
无需数据库迁移。回滚使用之前的服务／Job 镜像组合和旧版结果。

生产验证、真实消息复核与阈值校准、不可变原文证据快照、真实时段比较、Apify 实际费用
入库、原始快照持久归档仍待完成。线上 maxScale 20 与批准值 1 的差异及 Cloud SQL
恢复演练需要单独审查的运维操作，本次未修改，也未标记完成。
