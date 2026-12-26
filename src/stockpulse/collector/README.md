<p align="right"><a href="README.zh.md"><img src="../../../docs/assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../../../README.md) › [💻 Code](../README.md) › 💬 collector</sub>

# 💬 Collector

This is the only part of StockPulse that fetches posts from outside, and the only one that can spend money on them.

| File | What it does |
| --- | --- |
| [`apify_client.py`](apify_client.py) | Asks Apify, a paid collection service, for recent Tesla posts and turns the answer into StockPulse's own format |

**Three brakes on every request**

| 🛑 Limit | Value |
| --- | --- |
| Posts | 5 |
| Time | 60 seconds |
| Cost | $0.05 |

If a run fails, it is not repeated automatically, because a repeat would cost money again.
