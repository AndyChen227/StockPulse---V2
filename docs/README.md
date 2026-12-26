<p align="right"><a href="README.zh.md"><img src="assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../README.md) › 🧭 Docs</sub>

# 🧭 How it works

Imagine an assistant who checks a few investor posts before the market opens and after it closes, notes the mood, and calls you only when something is out of the ordinary. StockPulse does that automatically.

```mermaid
flowchart TB
    T["⏰ Timer<br/>weekdays 9:15 AM and 6:00 PM, New York"] --> J
    subgraph J["⚙️ The twice-daily job"]
        direction LR
        A["💬 Collect"] --> B["🧹 Check"] --> C["🧠 Mood and topic"] --> D["📊 Compare"]
    end
    J --> G[("🗄️ Database<br/>keeps everything")]
    J --> M["✉️ Email"]
    G --> W["🖥️ Dashboard<br/>only reads"]
    W --> O["🔐 Only I can sign in"]
```

| Step | In plain words | Read more |
| --- | --- | --- |
| 💬 **Collect** | Ask an outside service (Apify) for at most 5 new Tesla posts | [Code: collector](../src/stockpulse/collector/README.md) |
| 🧹 **Check** | Reject broken records, skip posts already saved | [Code map](../src/stockpulse/README.md) |
| 🌡️ **Mood** | An AI model labels each post Bullish 🟢 (optimistic), Neutral ⚪ or Bearish 🔴 (pessimistic) | [Sentiment evaluation](analysis/sentiment-evaluation.md) |
| 🏷️ **Topic** | Known words sort each post into themes such as earnings or self-driving | [Topic analysis](analysis/topic-analysis.md) |
| 🚨 **Compare** | Today against the typical day of the last four weeks | [Anomaly detection](analysis/anomaly-detection.md) |
| 🖥️ **Show** | Charts, topics and the original posts on one page | [Dashboard](dashboard.md) |

<img src="assets/dashboard-trends.png" alt="Trends page: the mood stays near zero for twelve days, jumps to +0.80, and an anomaly is explained below" width="88%">

<sub>Example data. The mood stays near 0 for twelve days and then jumps to +0.80. StockPulse marks the day as an anomaly and writes down why.</sub>

## 📚 Pages in this folder

**Start here**

| Page | Read it when you want to know |
| --- | --- |
| 🚦 [Current status](status.md) | what is live, what is not, and what must happen before the next release |
| 🖥️ [Dashboard](dashboard.md) | what each part of the web page shows |
| 📖 [Glossary](glossary.md) | what a word means |

**For engineers**

| Folder | Contents |
| --- | --- |
| 🔬 [`analysis/`](analysis/README.md) | How mood, topics and anomalies are worked out and tested |
| 🏗️ [`design/`](design/README.md) | API, database, cloud programs, and one big decision explained |
| ☁️ [`operations/`](operations/README.md) | Running it in the cloud, and the next release |
| 📅 [`history/`](history/README.md) | What was built when, the original plan, the current roadmap |
