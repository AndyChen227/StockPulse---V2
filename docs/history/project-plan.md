<p align="right"><a href="project-plan.zh.md"><img src="../assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../../README.md) › [🧭 Docs](../README.md) › [📅 History](README.md) › 🗺️ Product and delivery plan</sub>

# 🗺️ Product and delivery plan

> 💡 **In plain words**: The plan the first version was built against, and the checklist it had to pass. For today's state, read [current status](../status.md).

> Last updated: 2026-09-03
>
> Status: V1 operational launch accepted; isolated Cloud SQL restore drill explicitly deferred
> Product target: a private, cost-controlled Google Cloud Dashboard with complete history

Source implementation complete: snapshot correctness, sample gating, topic variants, evidence UI and offline review tools. Deployment, true session history and human calibration remain open.

## 1. Product outcome

StockPulse will be a private, explainable TSLA investor-sentiment monitor running twice each weekday on Google Cloud. The Dashboard must show what investors are discussing, how sentiment compares with history, whether the change is unusual, and which messages and topics explain it.

The product does not predict prices, trade, or provide financial advice.

## 2. Delivery status

| Stage | Outcome | Status |
|---|---|---|
| 1. Foundation | Cost-capped collection, validation, deduplication, local history, sentiment, CI | Complete |
| 2. Durable data | Run history, metrics, migrations, repository contract | Complete |
| 3. Analysis | Benchmark, pinned sentiment, topics, representatives | 150-example sentiment benchmark complete; topic/representative review remains |
| 4. Anomaly detection | Historical baseline, topic shift, explanations, replay safety | Engineering complete; production calibration remains |
| 5. Product API | Read APIs, filters, pagination, guarded actions | Read path complete; browser write action locked |
| 6. Dashboard | Responsive overview, trends, messages, and run history | Complete for first read-only release |
| 7. Cloud readiness | PostgreSQL, containers, pipeline, preflight, deployment contracts | Complete and CI-validated |
| 8. Google Cloud launch | Real resources, migration decision, IAP, schedule, operations | **V1 accepted; isolated restore drill deferred** |
| 9. Post-launch hardening | Observation, threshold calibration, alerts, action enablement | In progress: external failure alert live; calibration and action enablement remain |

## 3. First-release user experience

The owner signs in with an approved Google account and opens one private HTTPS Dashboard. It provides:

- Latest data freshness, run state, sentiment score, volume, confidence, and anomaly status
- Bullish/Neutral/Bearish distribution and historical charts
- Current and historical topic drivers
- Searchable and filterable source-message history
- Full run history, processing counts, versions, errors, retries, and external IDs
- Clear empty, loading, error, and readiness states

Manual collection remains visibly locked. The initial production system is operated by two weekday Scheduler jobs.

## 4. Approved launch boundaries

| Decision | First release |
|---|---|
| Region | `us-west1` |
| Access | Direct Cloud Run IAP; owner Google account only |
| Web service | Minimum 0, maximum 1 instance, 1 CPU, measure memory from 512 MiB |
| Pipeline | Separate pinned-model Cloud Run Job, one task, no retries, initial 15-minute timeout |
| Database | Cloud SQL PostgreSQL 17, `db-f1-micro`, single-zone, non-HA |
| Schedule | Weekdays 09:15 and 18:00 `America/New_York` |
| Recovery | Daily backup, seven-day PITR, deletion protection, successful on-demand backup; isolated restore drill deferred |
| Budget | USD 20 monthly alerts at 50%, 80%, and 100% |
| Credits | Use Welcome Credit only after console confirms eligibility |
| Manual actions | Disabled until identity, CSRF, dispatch, and distributed idempotency are complete |

## 5. Exact next steps

### Completed production foundation

1. [x] Created `stockpulse-production` under the `uw.edu` organization and attached billing with the USD 300 trial credit.
2. [x] Configured the USD 20 budget alerts, enabled required APIs, and created the service, pipeline, and Scheduler service accounts.
3. [x] Created the `stockpulse` Artifact Registry repository in `us-west1`.
4. [x] Provisioned Cloud SQL PostgreSQL 17 with the approved database, least-privilege role/user, backups, PITR, and deletion protection.
5. [x] Created narrowly scoped database and Apify secrets.
6. [x] Built and deployed the Dashboard image with Cloud SQL runtime settings and direct IAP, then verified that the UI is live.
7. [x] Closed the history-migration gate: no local SQLite snapshot was found, so migration was skipped and no placeholder history was manufactured.

### Completed V1 rollout and validation

8. [x] Built Pipeline v3 from `deploy/containers/job.Dockerfile`, published it, and deployed the Job by immutable digest.
9. [x] Completed one bounded five-message run and verified PostgreSQL writes, durable run history, logs, limits, and successful exit.
10. [x] Verified daily-summary, anomaly-test, and failure-test Gmail delivery with durable duplicate suppression.
11. [x] Created and end-to-end validated both no-retry weekday Scheduler jobs.
12. [x] Verified the live Dashboard, compatible image/revision, production data, error logs, backup controls, and external Job-failure alert.
13. [x] Recorded immutable image references and operating evidence without recording secret values.

### Open post-acceptance recovery exercise

14. [ ] Restore the accepted backup to a separate temporary Cloud SQL instance,
    validate it privately, then remove it. The 2026-08-21 attempt received HTTP
    403 before instance creation; no temporary resource or cost was left behind.

## 6. Launch definition of done

V1 operational launch is accepted with the isolated restore drill recorded as
an owner-approved exception. The accepted gates are:

- Owner-only HTTPS/IAP access is verified and anonymous access is denied
- Data survives service and Job restarts in PostgreSQL
- Both weekday schedules execute successfully without duplicate paid runs
- Dashboard shows messages, metrics, topics, anomalies, and full run history
- Every run is traceable through versions, counts, errors, and external IDs
- Secrets are absent from Git, images, logs, screenshots, and client JavaScript
- Budget alerts, structured logs, backups, PITR, and deletion protection are verified
- Backup creation, PITR configuration, and application/Job rollback procedures have evidence; the isolated restore drill remains an explicit open recovery gate
- The deployed image digests and configuration manifest are recorded
- The runbook reflects the actual resources and operating procedure

## 7. Work after first launch

Priority order after a stable observation period:

1. Add second-review and safely adapted real-message patterns to the 150-example sentiment benchmark without opening the held-out split.
2. Evaluate topics and representative ranking on real messages.
3. Calibrate anomaly thresholds with twice-daily history.
4. Observe external failure-alert and application-email delivery, and tune notification signal after enough production history exists.
5. Retrieve actual Apify spend where supported and show it in run history.
6. Decide whether raw snapshots require durable cloud archival.
7. Add verified IAP identity propagation, CSRF protection, distributed idempotency, and Job dispatch before unlocking manual collection.
8. Consider more symbols or sources only after TSLA reliability and cost are understood.

## 8. Change-control rules

- No paid or state-changing cloud action without explicit owner approval.
- No automatic retry around paid collection in the first release.
- No public Dashboard access.
- No secret values in repository files or documentation.
- No mutable image tags in deployment artifacts.
- No schedule creation before an unscheduled Job succeeds.
- Update README, this plan, project history, and runbook when launch status changes.

## 9. V1.1 no-cost signal-clarity update — 2026-08-28

Commit [`fde13dc`](https://github.com/AndyChen227/StockPulse/commit/fde13dc4e3a2451d31ebdde6f00710051de95891)
completed the first post-launch P0 upgrade without increasing Apify collection or
changing cloud resources:

- Replaced ambiguous discussion-volume wording with bounded-sample terminology.
- Added `No data`, `Insufficient sample`, `Limited sample`, and
  `Full daily bounded sample` states to the API, Dashboard, and email context.
- Derived Morning/Evening collection sessions from durable run timestamps in
  `America/New_York` without a schema migration.
- Changed anomaly notification deduplication so identical results remain
  suppressed while a materially changed evening result can follow a morning alert.
- Added API, session, sample-context, notification, and deduplication tests.

The source change passed 151 local tests, with 8 PostgreSQL integration tests
skipped locally as designed. It was merged to `main` and deployed to GCP from
commit `13361ce` on 2026-09-02. The release retained the existing infrastructure
and paid-collection boundaries; immutable image, revision, execution, and
verification evidence is recorded in the cloud runbook.
