<p align="right"><a href="README.zh.md"><img src="../docs/assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../README.md) › ☁️ deploy</sub>

# ☁️ Running it in the cloud

These files describe how StockPulse runs on Google Cloud. They are templates: having them here changes nothing in the cloud.

```mermaid
flowchart LR
    A["📝 My settings<br/>approved by me"] --> B["🧾 render.py<br/>checks and fills in"] --> C["📄 Finished files"] --> D["🙋 I apply them<br/>by hand"] --> E["☁️ Google Cloud"]
```

| File | What it is |
| --- | --- |
| 📦 [`containers/`](containers/README.md) | Recipes for packing the two cloud programs |
| 📝 [`config.example.json`](config.example.json) | Example of the settings: project, region, times |
| 🧾 [`render.py`](render.py) | Checks the settings and fills in the templates. Works without internet |
| 🖥️ [`service.yaml.tmpl`](service.yaml.tmpl) | Template for the Dashboard |
| ⚙️ [`job.yaml.tmpl`](job.yaml.tmpl) | Template for the twice-daily job |

> [!IMPORTANT]
> The code here is newer than what runs in the cloud. Before the next release, stored messages need the new topic labels and the anomaly check must be replayed: [what to do first](../docs/status.md#before-release).

## 🧾 Prepare the files

Copy `config.example.json` to a place outside this repository, fill in the real values, and set `approval_recorded` to `true` only after everything has been approved. Then:

```powershell
python deploy/render.py C:\secure\stockpulse-deployment.json
```

The results are written to `build/deployment`, which Git ignores: the two filled-in templates, one timer script per daily run, and a list of checksums.

`render.py` stops if something is risky: a program version that could change later, a password without a version number, an unapproved region, or the wrong times.

## 🔐 Who gets which password

| Program | Database | Collecting (Apify) | Email |
| --- | :-: | :-: | :-: |
| 🖥️ Dashboard | ✅ | – | – |
| ⚙️ Twice-daily job | ✅ | ✅ | ✅ |

The passwords themselves are kept in Google's Secret Manager, never in these files.

## ✉️ Test the emails

This sends one email marked `[TEST]`, without collecting posts or touching the database. Use `failure` instead of `anomaly` for the other type.

```powershell
gcloud run jobs execute stockpulse-daily-pipeline --project stockpulse-production --region us-west1 --args=--test-notification,anomaly --wait
```

Applying files to the cloud is a separate step: follow the [runbook](../docs/operations/google-cloud-runbook.md).
