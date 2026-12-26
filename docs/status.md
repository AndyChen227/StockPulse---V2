<p align="right"><a href="status.zh.md"><img src="assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../README.md) › [🧭 Docs](README.md) › 🚦 Current status</sub>

# 🚦 Current status

<sub>Last updated: December 26, 2026. The cloud entries come from the last recorded release check on September 2, 2026.</sub>

```mermaid
flowchart LR
    A["✅ Version 1<br/>Aug 21"] --> B["✅ Version 1.1<br/>Sep 2 · live"] --> C["🚧 Correctness update<br/>code finished, not live"] --> D["⏳ Test on real posts<br/>and tune the limits"]
```

## ✅ Live in the cloud

| What | Note |
| --- | --- |
| Collection and analysis | Version 1.1, weekdays at 9:15 AM and 6:00 PM New York time |
| Dashboard | Private; only my Google account can open it |
| Emails | Daily summary, unusual change, and failure |
| Safety net | Daily database backups, a $20 monthly budget warning, and a separate alert if the job itself breaks |

## 🚧 Finished in the code, not live yet

The [correctness update](operations/next-release.md) ([pull request 40](https://github.com/AndyChen227/StockPulse/pull/40)) was merged on December 25, 2026. The cloud still runs version 1.1. It fixes two problems: an evening result could be lost if the morning already had one, and a day with too few posts could look "normal".

<a id="before-release"></a>

> [!IMPORTANT]
> **Before this update goes live:**
> 1. Run all checks and build both cloud programs again.
> 2. **Fill in the past:** give the stored messages the new version of the topic labels, until none are left over.
> 3. **Replay the anomaly check** on the stored data. This does not collect new posts.
> 4. Only then read results that depend on topics. Until then these views can be empty.
>
> Full procedure: [validation and rollout](operations/next-release.md#validation-and-rollout).

## 🧪 Works, but needs more evidence

- The AI was tested on 150 sentences I wrote, not on labeled real posts.
- The limits for "unusual" (mood 0.35, topic share 25 percentage points) are first estimates.

## 🔒 Switched off on purpose

- **"Collect now" button.** It would spend money from a web page. It first needs a verified sign-in and protection against double clicks.

## ⏳ Open tasks

- Practice restoring a backup into a separate database. The attempt on August 21 was refused by Google Cloud (error 403).
- The live Dashboard may grow to 20 copies, while the plan says 1. Correcting that needs a separate decision.
- Decide whether the raw collected files should also be kept in the cloud.
