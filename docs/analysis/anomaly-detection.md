<p align="right"><a href="anomaly-detection.zh.md"><img src="../assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../../README.md) › [🧭 Docs](../README.md) › [🔬 Analysis](README.md) › 🚨 Anomaly detection</sub>

# 🚨 Anomaly detection

> 💡 **In plain words**: Today is compared with a typical day of the last four weeks. If the mood or the topics moved far enough, the day is marked as unusual, together with the reason.

## Status and baseline

The September 6 source update uses detector V2 (`2:bounded-sample-median`); production
remains the recorded V1.1 release until deployment. See the [release record](../operations/next-release.md).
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
