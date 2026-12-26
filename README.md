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

```mermaid
flowchart LR
    A["💬 Collect<br/>at most 5 posts"] --> B["🧹 Check<br/>remove duplicates"]
    B --> C["🧠 Understand<br/>AI judges the mood<br/>and finds the topic"]
    C --> D["📊 Compare<br/>with the last 4 weeks"]
    D --> E["🖥️ Show<br/>web Dashboard"]
    D --> F["✉️ Tell me<br/>by email"]
```

It does **not** predict prices, buy or sell anything, or give financial advice.

## 🚦 Where it stands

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

| Folder | What you find there |
| --- | --- |
| 🧭 [`docs/`](docs/README.md) | How it works, current status, methods, design decisions, history |
| 💻 [`src/stockpulse/`](src/stockpulse/README.md) | The program itself, every file explained |
| ☁️ [`deploy/`](deploy/README.md) | What is needed to run it on Google Cloud |
| 🎯 [`evaluations/`](evaluations/README.md) | Practice sentences and AI test results |
| 🧪 [`tests/`](tests/README.md) | 174 automatic checks |
| ⚙️ [`config/`](config/README.md) | Settings template and the list of required packages |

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
