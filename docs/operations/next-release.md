<p align="right"><a href="next-release.zh.md"><img src="../assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../../README.md) › [🧭 Docs](../README.md) › [☁️ Operations](README.md) › 🚧 Next release: signal correctness</sub>

# 🚧 Next release: signal correctness

> 💡 **In plain words**: This improvement is finished in the code but **not running in the cloud yet**. Before it goes live, old messages must be given the new topic labels and the anomaly check must be replayed.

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
