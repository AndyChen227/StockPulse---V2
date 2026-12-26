# Anomaly Detection / 异常检测

[English](#english) · [简体中文](#简体中文)

# English

## Status and baseline

The September 6 source update uses detector V2 (`2:bounded-sample-median`); production
remains the recorded V1.1 release until deployment. See the [release record](../product/signal-quality-correctness.md).
The V2 rules use up to 28 prior calendar days and require seven comparable prior days.
Current and historical samples must have at least five analyzed messages and belong to
the same completeness band (5–9 or 10+). This does not reconstruct actual collection sessions.
The historical V1 detector used an unrestricted daily median and a 2x volume rule.

V2 retains a 0.35 sentiment-shift threshold and a 25-percentage-point topic-assignment
share threshold with at least three current topic assignments. These are provisional,
not calibrated production-quality claims. Topic shifts are suppressed if any eligible
history day has no topic aggregates: missing backfill must not become a zero-share baseline.
Bounded sample-count changes no longer trigger an activity anomaly. The count ratio is
descriptive only. Topic share uses multi-label assignments, not unique-message market share.

## Result states

| Status | Meaning |
|---|---|
| `insufficient_sample` | Fewer than five current messages; no rule may alert |
| `insufficient_history` | Fewer than seven comparable prior days; no alert |
| `normal` | Eligible sample/history; no analytical threshold crossed |
| `anomaly` | Sentiment and/or topic threshold crossed |

One analytical signal yields medium severity; two yield high severity. Severity does not
measure investment risk or factual correctness. Sample completeness is not statistical certainty.

## Snapshots and notifications

The fingerprint includes date, analysis/topic/detector versions, eligible metric inputs
(including update timestamps) and relevant topic aggregates. Same-day changes create
separate stored snapshots. Unchanged replay inserts nothing. Latest reads use metric date,
creation timestamp and fingerprint. Earlier results remain available for audit.
Only previous dates enter the baseline; future topics cannot change an earlier fingerprint.
Daily aggregate replay cannot recover morning states that were never saved.

Notification identity is separate from snapshot identity: identical material signals do
not send again just because an input timestamp changes. A changed signal can send a later
same-day alert. Dashboard and email expose the evaluation ID; email contains its baseline
and sample context. Related Dashboard messages are current stored records, not immutable
original-input evidence. Old-version snapshots remain stored but are excluded by default API filters.

## Offline operation and calibration

```powershell
python -m stockpulse.main --detect-anomalies
python -m stockpulse.main --replay-anomalies
python -m stockpulse.main --anomalies
python -m stockpulse.quality_review replay --input data/history-export.json --output data/calibration-report.json
```

These commands do not collect from Apify. The first two write local/configured database
evaluations; `quality_review` only writes a new report file. Its input contract and review
procedure are in the release record. Collect human event judgements before claiming false-positive
rates or selecting a new threshold. Actual production calibration and session-level history remain open.

# 简体中文

## 状态与基线

9 月 6 日源码更新使用 V2 检测器（`2:bounded-sample-median`）；部署前生产环境仍为
已记录的 V1.1。详见[发布记录](../product/signal-quality-correctness.md)。V2 使用此前
最多 28 个日历日，至少需要七个可比较的历史日。当前和历史样本必须至少有五条已分析
消息，并处于同一完整度档位（5–9 或 10+）。这不等于恢复实际采集时段。
历史 V1 使用未按档位筛选的每日中位数和两倍数量规则。

V2 保留 0.35 的情绪变化阈值、25 个百分点的话题分配占比变化阈值，并要求当前该话题
至少三次分配。这些阈值仍是暂定值，不能宣称已经完成生产质量校准。如果任一符合条件
的历史日没有话题聚合，则不产生话题异常：缺失回填不能当成零占比基线。
有限样本条数变化不再触发活跃度异常；数量比只用于描述。话题占比按多标签分配计数，
不等于独立消息的市场份额。

## 结果状态

| 状态 | 含义 |
|---|---|
| `insufficient_sample` | 当前少于五条消息，任何规则均不可告警 |
| `insufficient_history` | 可比较的历史不足七天，不告警 |
| `normal` | 样本和历史符合条件，未跨越分析阈值 |
| `anomaly` | 情绪和／或话题阈值被触发 |

一个分析信号对应中等严重度，两个对应高严重度。严重度不表示投资风险或事实正确性。
样本完整不等于统计确定性。

## 快照与通知

指纹包含日期、分析／话题／检测器版本、符合条件的指标输入（含更新时间）和相关话题
聚合。同日变化保存为不同快照；相同输入重放不重复插入。最新查询按指标日期、创建时间、
指纹排序。较早结果保留审计。基线仅使用更早日期；未来话题不会影响过去指纹。
每日聚合重放不能恢复未曾保存的早间状态。

通知身份与快照身份分开：仅输入时间变化不会重复发送相同实质信号；信号变化后可以在
同日发送后续提醒。看板和邮件展示评估编号，邮件带基线和样本说明。看板相关消息为当前
保存的记录，并非不可变的原始输入证据。旧版本快照保留，但默认 API 不读取。

## 离线操作与校准

```powershell
python -m stockpulse.main --detect-anomalies
python -m stockpulse.main --replay-anomalies
python -m stockpulse.main --anomalies
python -m stockpulse.quality_review replay --input data/history-export.json --output data/calibration-report.json
```

这些命令不会从 Apify 采集。前两项会写入本地／已配置数据库的评估结果；`quality_review`
仅创建新的报告文件。输入契约和复核流程见发布记录。在宣称误报率或选定新阈值之前，
必须补充人工事件判断。真实生产校准和时段级历史仍待完成。
