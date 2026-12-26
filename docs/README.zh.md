<p align="right"><a href="README.md"><img src="assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../README.zh.md) › 🧭 文档</sub>

# 🧭 工作原理

想象有一位助理，在开盘前和收盘后各看几条投资者帖子，记下情绪，只有出现反常情况时才通知你。StockPulse 把这件事自动化了。

```mermaid
flowchart TB
    T["⏰ 定时器<br/>工作日纽约时间 9:15 和 18:00"] --> J
    subgraph J["⚙️ 每天两次的任务"]
        direction LR
        A["💬 收集"] --> B["🧹 检查"] --> C["🧠 情绪和话题"] --> D["📊 比较"]
    end
    J --> G[("🗄️ 数据库<br/>保存全部记录")]
    J --> M["✉️ 邮件"]
    G --> W["🖥️ 看板<br/>只读取"]
    W --> O["🔐 只有我能登录"]
```

| 步骤 | 通俗解释 | 详细内容 |
| --- | --- | --- |
| 💬 **收集** | 向外部服务 Apify 请求最多 5 条新的特斯拉帖子 | [代码：collector](../src/stockpulse/collector/README.zh.md) |
| 🧹 **检查** | 拒绝损坏的记录，跳过已保存的帖子 | [代码地图](../src/stockpulse/README.zh.md) |
| 🌡️ **情绪** | AI 模型给每条帖子标上看多 🟢（乐观）、中性 ⚪ 或看空 🔴（悲观） | [情绪判断评测](analysis/sentiment-evaluation.zh.md) |
| 🏷️ **话题** | 根据已知词语，把帖子归到财报、自动驾驶等主题 | [话题分析](analysis/topic-analysis.zh.md) |
| 🚨 **比较** | 把今天和最近四周的平常一天对照 | [异常检测](analysis/anomaly-detection.zh.md) |
| 🖥️ **展示** | 在一个页面上显示图表、话题和原帖 | [数据看板](dashboard.zh.md) |

<img src="assets/dashboard-trends.png" alt="趋势页面：情绪十二天都在零附近，随后跳到 +0.80，下方解释了异常原因" width="88%">

<sub>示例数据。情绪连续十二天在 0 附近，然后跳到 +0.80。StockPulse 把这一天标为异常，并写下原因。</sub>

## 📚 本文件夹的页面

**从这里开始**

| 页面 | 想知道什么时阅读 |
| --- | --- |
| 🚦 [当前状态](status.zh.md) | 哪些已上线、哪些没有、下次发布前必须做什么 |
| 🖥️ [数据看板](dashboard.zh.md) | 网页上每个部分显示什么 |
| 📖 [名词解释](glossary.zh.md) | 某个词是什么意思 |

**写给工程师**

| 文件夹 | 内容 |
| --- | --- |
| 🔬 [`analysis/`](analysis/README.zh.md) | 如何得出并检验情绪、话题和异常 |
| 🏗️ [`design/`](design/README.zh.md) | 接口、数据库、云端程序，以及一次重要决定 |
| ☁️ [`operations/`](operations/README.zh.md) | 云端运行和下一次发布 |
| 📅 [`history/`](history/README.zh.md) | 什么时候做了什么、最初计划、当前路线图 |
