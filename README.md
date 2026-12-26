<p align="right"><a href="README.zh.md"><img src="docs/assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<div align="center">

# 📈 StockPulse

**A small robot analyst that reads what investors say about Tesla and tells me when the mood suddenly changes.**<br>
Twice every weekday it collects a few posts, uses AI to judge the mood, compares it with the past weeks, and explains what changed.

<img src="docs/assets/dashboard-overview.png" alt="StockPulse Dashboard: sentiment score, sample size, confidence and an anomaly warning" width="92%">

<sub>The Dashboard running on my computer with made-up example posts. These are not real market results.</sub>

[![Tests](https://github.com/AndyChen227/StockPulse/actions/workflows/tests.yml/badge.svg)](https://github.com/AndyChen227/StockPulse/actions/workflows/tests.yml)

[🧭 How it works](docs/README.md) &nbsp;·&nbsp; [🚦 Status](docs/status.md) &nbsp;·&nbsp; [🖥️ Dashboard](docs/dashboard.md) &nbsp;·&nbsp; [💻 Code](src/stockpulse/README.md) &nbsp;·&nbsp; [☁️ Cloud](deploy/README.md) &nbsp;·&nbsp; [📖 Glossary](docs/glossary.md)

</div>

## 👀 What it does

People discuss Tesla stock (ticker: TSLA) on a website called Stocktwits. StockPulse answers four questions about that discussion:

| | Question | Example answer |
| :-: | --- | --- |
| 💬 | What are people talking about? | Mostly earnings |
| 🌡️ | Is the mood optimistic or pessimistic? | Optimistic, +0.80 on a scale from −1 to +1 |
| 🚨 | Is that unusual? | Yes, a typical recent day is around 0 |
| 🔎 | Why? | Here are the posts and topics behind it |

<img src="docs/assets/pipeline.en.svg" alt="Five steps: collect posts, check them, let AI understand them, compare with the last four weeks, tell me by web page and email" width="100%">

It does **not** predict prices, buy or sell anything, or give financial advice.

## 🚦 Where it stands

<img src="docs/assets/progress.en.svg" alt="Road with five milestones: version 1 and 1.1 are live, the correctness update is finished in the code but not live" width="100%">

| | Part | State |
| :-: | --- | --- |
| ✅ | Collecting, AI analysis, Dashboard, emails | Running on Google Cloud since August 2026; version 1.1 since September 2 |
| ✅ | Automatic runs | Weekdays at 9:15 AM and 6:00 PM New York time |
| 🚧 | More reliable anomaly check | Finished in the code, [not released to the cloud yet](docs/operations/next-release.md) |
| 🧪 | Accuracy | Tested on 150 practice sentences; not yet on a labeled set of real posts |
| 🔒 | "Collect now" button | Locked on purpose until it is safe to press |

<sub>✅ live · 🚧 built, not live · 🧪 works, needs more evidence · 🔒 switched off on purpose. The live entries come from the last recorded release check. Details: [current status](docs/status.md).</sub>

## 🔍 Three things worth a look

- **Spending is limited by design.** One collection asks for at most 5 posts and may cost at most $0.05. A failed paid run is never repeated automatically. → [Runbook](docs/operations/google-cloud-runbook.md)
- **The "finance" AI lost.** I compared a general social-media model with one trained on financial text. On 105 practice sentences the general one was right 76% of the time, the finance one 61%, while being more sure of itself. → [Evaluation](docs/analysis/sentiment-evaluation.md)
- **Small samples are labeled as small.** Five posts are not "the market", so every number says how many posts it is based on, and fewer than five posts never raise an alarm. → [Anomaly detection](docs/analysis/anomaly-detection.md)

## 🗂️ What is in this repository

| <a href="docs/README.md"><img src="docs/assets/folder-docs.svg" alt="docs" width="140"></a> | <a href="src/stockpulse/README.md"><img src="docs/assets/folder-src.svg" alt="src" width="140"></a> | <a href="deploy/README.md"><img src="docs/assets/folder-deploy.svg" alt="deploy" width="140"></a> |
| :-: | :-: | :-: |
| **[`docs/`](docs/README.md)**<br>How it works, current status, methods, design decisions, history | **[`src/`](src/stockpulse/README.md)**<br>The program itself, every file explained | **[`deploy/`](deploy/README.md)**<br>What is needed to run it on Google Cloud |
| <a href="evaluations/README.md"><img src="docs/assets/folder-evaluations.svg" alt="evaluations" width="140"></a> | <a href="tests/README.md"><img src="docs/assets/folder-tests.svg" alt="tests" width="140"></a> | <a href="config/README.md"><img src="docs/assets/folder-config.svg" alt="config" width="140"></a> |
| **[`evaluations/`](evaluations/README.md)**<br>Practice sentences and AI test results | **[`tests/`](tests/README.md)**<br>174 automatic checks | **[`config/`](config/README.md)**<br>Settings template and the list of required packages |

<a id="try-it"></a>

## ▶️ Try it

You need Python 3.11 or 3.12. This starts the Dashboard on your own computer. It is empty at first and costs nothing.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
stockpulse-api
```

Then open `http://localhost:8080`. More commands: [the program](src/stockpulse/README.md#commands).

---

<sub>[MIT License](LICENSE). StockPulse is an engineering project for information only, not financial advice.</sub>
