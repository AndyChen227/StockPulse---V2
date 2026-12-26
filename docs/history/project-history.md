<p align="right"><a href="project-history.zh.md"><img src="../assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../../README.md) › [🧭 Docs](../README.md) › [📅 History](README.md) › 📅 Project history</sub>

# 📅 Project history

> 💡 **In plain words**: What was built, in order, with a link to every change.

> Snapshot: 2026-08-28
>
> Repository: [AndyChen227/StockPulse](https://github.com/AndyChen227/StockPulse)
>
> Scope: merged work through pull request #34, V1 production acceptance, operational follow-up, and the V1.1 bounded-sample clarity update
>
> Cloud state: V1 Dashboard, Pipeline v3, Gmail notifications, both weekday Scheduler triggers, external failure alert, and backup controls live

2026-09-06 source milestone: implemented signal correctness and explanation changes documented in the linked release record; no production deployment performed.

## 1. Why the project exists

StockPulse began as a small TSLA sentiment experiment and has developed into an operational cloud monitoring product. Its purpose is to collect bounded Stocktwits discussions, preserve a trustworthy history, analyze sentiment and topics reproducibly, detect unusual changes, and make the evidence understandable in a polished Dashboard.

The product is deliberately narrow: one symbol, one discussion source, controlled collection frequency, no trading, and no price prediction. This keeps operating cost, evaluation scope, and failure behavior understandable before expansion.

## 2. Current milestone

The repository has completed the V1 engineering and production rollout path:

- The local end-to-end application works with SQLite.
- The Dashboard and read API work against stored history.
- PostgreSQL production reads, writes, migrations, and SQLite import are implemented.
- Service and AI pipeline containers are validated in CI.
- Production configuration fails safely when incomplete.
- Deployment templates are rendered offline and reject mutable or unsafe inputs.
- Two weekday schedules are encoded for 09:15 and 18:00 Eastern.
- The project, cost controls, IAM, secrets, Artifact Registry, and Cloud SQL foundation are provisioned in `us-west1`.
- The Dashboard is live on Cloud Run with direct IAP and managed Cloud SQL connectivity.
- Historical SQLite migration was skipped because no local snapshot was found.
- The bounded pipeline Job is deployed and its first production execution
  completed successfully with five analyzed messages.
- Daily summary and detailed anomaly/failure Gmail delivery is production
  validated with durable duplicate suppression.
- Both no-retry weekday Scheduler triggers are live and end-to-end validated.
- Cloud Monitoring provides an independent email alert for Job errors that
  occur before application-level failure mail can be sent.
- Daily backups, seven-day PITR, deletion protection, and a successful
  on-demand acceptance backup are active.

The project has reached **V1 operational acceptance**. The isolated Cloud SQL
restore drill is the documented exception: the 2026-08-21 attempt received HTTP
403 before instance creation and is explicitly deferred.

## 3. Milestone timeline

| PR | Milestone | Delivered outcome |
|---:|---|---|
| [#1](https://github.com/AndyChen227/StockPulse/pull/1) | Python foundation | Package layout, configuration, SQLite storage, CLI foundation, tests, and Python CI |
| [#2](https://github.com/AndyChen227/StockPulse/pull/2) | Collection | Cost-capped Apify collection, validation, raw snapshots, deduplication, and explicit paid-action boundary |
| [#3](https://github.com/AndyChen227/StockPulse/pull/3) | Sentiment | Local AI sentiment adapter, confidence metadata, versioned analysis, and safe reanalysis |
| [#4](https://github.com/AndyChen227/StockPulse/pull/4) | Product direction | Dashboard requirements, Google Cloud destination, staged delivery plan, and documentation policy |
| [#5](https://github.com/AndyChen227/StockPulse/pull/5) | Operational history | Durable collection/analysis run records and daily metrics |
| [#6](https://github.com/AndyChen227/StockPulse/pull/6) | Storage contracts | Schema versions, stricter validation, retry relationships, partial status, external IDs, and repository abstraction |
| [#7](https://github.com/AndyChen227/StockPulse/pull/7) | Evaluation baseline | Reproducible 36-example finance-direction benchmark and baseline metrics |
| [#8](https://github.com/AndyChen227/StockPulse/pull/8) | Model comparison | FinBERT candidate comparison; retained the pinned Twitter-RoBERTa adapter based on tracked results |
| [#9](https://github.com/AndyChen227/StockPulse/pull/9) | Topic analysis | Versioned, explainable, multi-label TSLA taxonomy and representative-message ranking |
| [#10](https://github.com/AndyChen227/StockPulse/pull/10) | Topic history | Daily topic counts, sentiment breakdowns, strength, confidence, and date filtering |
| [#11](https://github.com/AndyChen227/StockPulse/pull/11) | Anomaly baseline | Versioned 28-day rolling-median detector with minimum-history and minimum-volume safeguards |
| [#12](https://github.com/AndyChen227/StockPulse/pull/12) | Topic-shift evidence | Added topic-share changes and representative evidence to anomaly explanations |
| [#13](https://github.com/AndyChen227/StockPulse/pull/13) | Dashboard API | Health, readiness, overview, metrics, topics, anomalies, and run-history read endpoints |
| [#14](https://github.com/AndyChen227/StockPulse/pull/14) | Message explorer API | Cursor pagination, search, filters, source links, AI metadata, and topic assignments |
| [#15](https://github.com/AndyChen227/StockPulse/pull/15) | API completion | Stable envelopes, validation errors, run detail, pagination boundaries, and read-contract tests |
| [#16](https://github.com/AndyChen227/StockPulse/pull/16) | Initial Dashboard | Responsive overview, trends, messages, run history, and explicit loading/empty/error states |
| [#17](https://github.com/AndyChen227/StockPulse/pull/17) | Visual refinement | Wider responsive layout, improved visual hierarchy, updated color system, and motion with reduced-motion support |
| [#18](https://github.com/AndyChen227/StockPulse/pull/18) | Service container | Cloud Run-compatible Dashboard/API image, health behavior, non-root runtime, and CI smoke test |
| [#19](https://github.com/AndyChen227/StockPulse/pull/19) | PostgreSQL foundation | Cloud SQL choice, secret configuration, bounded pool, and ordered PostgreSQL schema migrations |
| [#20](https://github.com/AndyChen227/StockPulse/pull/20) | PostgreSQL reads | Dashboard repository reads implemented for PostgreSQL with shared behavior contracts |
| [#21](https://github.com/AndyChen227/StockPulse/pull/21) | PostgreSQL writes | Transactional message, run, analysis, topic, metric, and anomaly writes |
| [#22](https://github.com/AndyChen227/StockPulse/pull/22) | Production image | Service container includes the PostgreSQL runtime and validates production database configuration |
| [#23](https://github.com/AndyChen227/StockPulse/pull/23) | Data migration | Previewable, idempotent SQLite-to-PostgreSQL migration with retry links and source-key verification |
| [#24](https://github.com/AndyChen227/StockPulse/pull/24) | Guarded actions | Bounded collection request contract, confirmation semantics, idempotency boundary, and disabled-by-default behavior |
| [#25](https://github.com/AndyChen227/StockPulse/pull/25) | Launch architecture | Pre-cloud runbook covering region, IAP, IAM, Cloud SQL, cost, backups, rollout, rollback, and free-credit cautions |
| [#26](https://github.com/AndyChen227/StockPulse/pull/26) | Daily pipeline Job | One idempotent collect-to-anomaly command and separate pinned-model Job image |
| [#27](https://github.com/AndyChen227/StockPulse/pull/27) | Production preflight | Service/Job configuration validation with credential-safe diagnostics and local SQLite compatibility |
| [#28](https://github.com/AndyChen227/StockPulse/pull/28) | Deployment contracts | Reviewed Cloud Run service/Job templates, offline renderer, immutable digests, numeric secrets, checksums, and approval gate |
| [#29](https://github.com/AndyChen227/StockPulse/pull/29) | Twice-daily schedule | Separate no-retry weekday Scheduler contracts for 09:15 and 18:00 `America/New_York` |
| [#30](https://github.com/AndyChen227/StockPulse/pull/30) | Documentation refresh | Rebuilt the English-first bilingual README, project plan, history, and documentation index |
| [#31](https://github.com/AndyChen227/StockPulse/pull/31) | Repository navigation | Added the repository file map and local directory guides; the later layout correction removes the conflicting `.github/README.md` |
| [#32](https://github.com/AndyChen227/StockPulse/pull/32) | Repository organization | Restored the product README, grouped configuration and container files, updated every runtime reference, and added layout regression tests |
| [#33](https://github.com/AndyChen227/StockPulse/pull/33) | Documentation organization | Organized documentation by product, architecture, analysis, operations, reference, and decision domains |
| [#34](https://github.com/AndyChen227/StockPulse/pull/34) | Dashboard redesign | Delivered the TSLA telemetry-inspired production Dashboard visual system |
| [`48bfb15`](https://github.com/AndyChen227/StockPulse/commit/48bfb15) | Production deployment record | Recorded the live Dashboard, deployed Google Cloud foundation, skipped SQLite migration, and remaining Job/Scheduler work |
| [`762d487`](https://github.com/AndyChen227/StockPulse/commit/762d487) | V1 production acceptance | Recorded Pipeline v3, Gmail and Scheduler validation, compatible Dashboard release, immutable artifacts, backup evidence, and the transient readiness incident |
| [`e3986e9`](https://github.com/AndyChen227/StockPulse/commit/e3986e9) | Operational follow-up | Recorded the independent Cloud Monitoring failure alert and the explicitly deferred isolated restore drill |
| [`fde13dc`](https://github.com/AndyChen227/StockPulse/commit/fde13dc4e3a2451d31ebdde6f00710051de95891) | V1.1 bounded-sample clarity | Added honest sample-status labels, Morning/Evening session context, bounded-sample Dashboard and email wording, and material-state anomaly notification deduplication without new collection cost |

## 4. End-to-end behavior today

### Local path that can run now

1. Load configuration and open/migrate SQLite.
2. Optionally start one explicitly requested, cost-capped Apify Actor run.
3. Validate records, canonicalize timestamps, reject invalid items, and deduplicate by `messageId`.
4. Store source messages and the operational run record.
5. Analyze records missing the current pinned sentiment version.
6. Assign versioned topics and representative-message scores.
7. Calculate daily sentiment, volume, confidence, and topic metrics.
8. Evaluate the date against the versioned historical anomaly baseline.
9. Read all stored results through the API and Dashboard.

The Dashboard alone is safe to open: page loads, refreshes, searches, and filters never invoke Apify.

### CI path that runs now

Each change is checked across five surfaces:

1. Python 3.11 tests
2. Python 3.12 tests
3. Dashboard service container build and smoke test
4. Pinned-model pipeline Job image build and model-load smoke test
5. PostgreSQL integration behavior

After the bilingual-documentation regression check was added, the 2026-08-21
local baseline now runs 151 tests: 143 pass and 8 PostgreSQL integration tests are
intentionally skipped locally and are executed with PostgreSQL 17 in CI.

### Cloud path in production

The production project and supporting resources are live. The Dashboard and
Pipeline v3 are pinned by immutable image digests, Cloud SQL is the system of
record, Gmail notifications and both Scheduler triggers are validated, and an
independent Cloud Monitoring policy covers Cloud Run Job errors. Secret values
remain outside Git. No SQLite production import occurred because no local
source snapshot was available.

## 5. Major engineering decisions

### Cost is a product requirement

- TSLA only in the first release
- Five-item default collection cap
- 60-second Actor timeout
- USD 0.05 recorded run ceiling
- No automatic retry around paid collection
- Cloud Run service scales to zero
- One maximum service instance initially
- Small, single-zone PostgreSQL instance initially
- USD 20 monthly alert budget with three thresholds

### Reproducibility is explicit

Sentiment, topics, and anomaly outputs carry version metadata. The model repository revision and confidence threshold are pinned into the analysis version so a result can be explained and safely recomputed.

### History is part of the product

Runs preserve status, start/end time, limits, counts, bounded errors, retry relationships, and Apify identifiers. Message and metric history is not treated as a temporary by-product of the Dashboard.

### Cloud service and batch work are separated

The lightweight web service does not load the AI model. A separate Cloud Run Job image contains the pinned model runtime and executes the bounded pipeline. The service receives only its database secret; the Job receives database and Apify secrets.

### Destructive and paid actions fail closed

The browser collection control is visible but locked. Production configuration rejects incomplete settings, mutable image tags, unversioned secrets, mismatched projects, and unapproved rendering.

## 6. Validation evidence

| Area | Evidence |
|---|---|
| Sentiment | 36 balanced synthetic finance-direction examples; 88.9% accuracy and 89.2% macro F1 for the retained baseline; provisional, not production acceptance |
| Storage | Ordered SQLite and PostgreSQL migrations, backend contract tests, idempotent import, and source-key verification |
| API | Response models, stable error envelope, filters, pagination, readiness, and action-boundary tests |
| UI | Desktop/tablet/mobile layout, keyboard focus, reduced-motion handling, and explicit non-happy states |
| Containers | Service health smoke test and pinned-model Job load/inference smoke test |
| Deployment | Offline rendering, manifest checksums, immutable digests, numeric secret versions, region/project/schedule validation |
| CI | Python 3.11, Python 3.12, service image, Job image, and PostgreSQL checks |

## 7. Known limitations and technical debt

1. The sentiment benchmark now contains 150 balanced synthetic examples with a 105/45 development/held-out split. It still needs second-person review and safely adapted real-message patterns before production acceptance.
2. Topic taxonomy and representative ranking need a manually labeled real-message evaluation.
3. Anomaly thresholds need calibration after enough real twice-daily history exists.
4. The configured Apify cost ceiling is recorded, but actual settled spend is not retrieved into run history.
5. Raw JSON snapshots are local artifacts; durable cloud archival is not yet specified.
6. Browser-triggered collection still needs verified IAP identity, CSRF protection, distributed idempotency, and a Cloud Run Jobs dispatcher.
7. Notification delivery now needs ongoing observation and signal tuning as
   real twice-daily history accumulates.
8. The initial shared-core Cloud SQL plan has no SLA and is intentionally non-HA.
9. The isolated Cloud SQL restore drill remains open after an HTTP 403 response
   before target-instance creation; rollback procedures and backup/PITR controls
   are documented, but a restored instance still needs private validation.
10. Historical price correlation, additional symbols, and additional social sources are outside V1 scope.

## 8. Approved cloud plan

- Region: `us-west1`
- Authentication: direct Cloud Run IAP, owner account only
- Service: request billing, minimum 0, maximum 1
- Database: Cloud SQL PostgreSQL 17, `db-f1-micro`, single-zone, non-HA
- Recovery: daily backups, seven-day PITR, deletion protection, successful on-demand backup; isolated restore drill deferred
- Scheduling: weekdays 09:15 and 18:00 Eastern, two jobs, no retries
- Budget: USD 20 monthly alerts at 50%, 80%, and 100%
- Credits: USD 300 Google Cloud trial credit confirmed and attached
- First release: manual Dashboard collection remains locked

## 9. Post-V1 follow-up

1. Complete and validate an isolated restore to a temporary Cloud SQL instance.
2. Calibrate anomaly and notification thresholds with representative history.
3. Add second-review and safely adapted real-message evidence to sentiment and topic evaluation data.
4. Decide whether raw Apify snapshots require durable cloud archival.
5. Keep manual Dashboard collection locked until IAP identity propagation,
   CSRF protection, distributed idempotency, and Job dispatch are complete.

## 10. V1.1 signal-clarity record — 2026-08-28

The owner chose not to increase the five-message Apify cap because additional
collection would consume limited free credits. The first no-cost P0 upgrade
therefore focused on extracting more trustworthy meaning from existing data:

- Dashboard, charts, emails, and alerts now call message counts a bounded sample
  rather than implying platform-wide discussion volume.
- Daily metrics expose four explicit sample states from no data through a full
  ten-message bounded day.
- API run records derive Morning/Evening Eastern collection sessions from existing
  timestamps, requiring no database migration or paid collection.
- Anomaly notification keys now hash material signal state. Identical results stay
  suppressed, while a changed evening evaluation can follow a morning alert.
- English-first bilingual API, Dashboard, product-plan, README, and history records
  describe the behavior and its cost boundary.

Validation completed with 151 local tests: 143 passed and the 8 PostgreSQL
integration tests were skipped locally as designed. The completed V1.1 source
landed on `main` at commit `13361ce` and was deployed to production on
2026-09-02. Cloud Build produced immutable Dashboard and Pipeline images; the
Dashboard revision passed direct-IAP browser verification, and a bounded
five-message Pipeline execution completed successfully with no Error-level
Cloud Run logs. Existing resource, schedule, retry, and collection-cost
boundaries were preserved.

## 11. V1.2 sentiment benchmark expansion — 2026-09-03

The finance-direction benchmark expanded from 36 to 150 balanced synthetic
examples, with 105 development and 45 held-out rows. V2 separates financial
topic, linguistic challenge, difficulty, and split metadata. The evaluation
runner now reports per-slice accuracy and Bullish/Bearish direction reversals,
remains backward-compatible with V1, and safely prints Emoji-bearing reports
on non-UTF-8 Windows consoles.

On the development split, pinned Twitter-RoBERTa scored 76.2% accuracy and
76.1% macro F1 with 4 direction reversals. Pinned ProsusAI FinBERT scored 61.0%
and 61.2% with 13 reversals despite higher average confidence. Twitter-RoBERTa
remains the experimental baseline. The 45 held-out rows were not evaluated,
and no production model, cloud resource, collection schedule, or cost boundary
changed.
