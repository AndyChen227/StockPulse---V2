<p align="right"><a href="README.md"><img src="../../../docs/assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../../../README.zh.md) › [💻 代码](../README.zh.md) › 💬 collector</sub>

# 💬 收集器

这是 StockPulse 中唯一从外部抓取帖子的部分，也是唯一会为此花钱的部分。

| 文件 | 作用 |
| --- | --- |
| [`apify_client.py`](apify_client.py) | 向付费收集服务 Apify 请求最近的特斯拉帖子，并转换成 StockPulse 自己的格式 |

**每次请求都有三道刹车**

| 🛑 限制 | 数值 |
| --- | --- |
| 帖子 | 5 条 |
| 时间 | 60 秒 |
| 花费 | 0.05 美元 |

运行失败后不会自动重试，因为重试会再次花钱。
