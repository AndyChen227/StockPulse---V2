<p align="right"><a href="README.md"><img src="docs/assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<div align="center">

# 📈 StockPulse

**一个小小的机器人分析员：阅读投资者对特斯拉的讨论，在情绪突然变化时告诉我。**<br>
每个工作日两次，它收集几条帖子，用 AI 判断情绪，和过去几周比较，并解释变化的原因。

<img src="docs/assets/dashboard-overview.png" alt="StockPulse 数据看板：情绪分数、样本数、置信度和异常提醒" width="92%">

<sub>数据看板在我的电脑上运行的截图，使用编写的示例帖子，不是真实市场结果。</sub>

[![Tests](https://github.com/AndyChen227/StockPulse/actions/workflows/tests.yml/badge.svg)](https://github.com/AndyChen227/StockPulse/actions/workflows/tests.yml)

[🧭 工作原理](docs/README.zh.md) &nbsp;·&nbsp; [🚦 当前状态](docs/status.zh.md) &nbsp;·&nbsp; [🖥️ 数据看板](docs/dashboard.zh.md) &nbsp;·&nbsp; [💻 代码](src/stockpulse/README.zh.md) &nbsp;·&nbsp; [☁️ 云端](deploy/README.zh.md) &nbsp;·&nbsp; [📖 名词解释](docs/glossary.zh.md)

</div>

## 👀 它能做什么

人们会在 Stocktwits 网站上讨论特斯拉股票（代码 TSLA）。StockPulse 针对这些讨论回答四个问题：

| | 问题 | 回答示例 |
| :-: | --- | --- |
| 💬 | 大家在聊什么？ | 主要是财报 |
| 🌡️ | 情绪乐观还是悲观？ | 乐观，+0.80（范围是 −1 到 +1） |
| 🚨 | 这反常吗？ | 反常，最近平常一天大约是 0 |
| 🔎 | 为什么？ | 列出背后的帖子和话题 |

<img src="docs/assets/pipeline.zh.svg" alt="五个步骤：收集帖子、检查、AI 理解、和最近四周比较、用网页和邮件告诉我" width="100%">

它**不会**预测股价、买卖股票，也不提供投资建议。

## 🚦 现在做到哪了

<img src="docs/assets/progress.zh.svg" alt="五个里程碑：第 1 版和 1.1 版已上线，正确性更新的代码已完成但还没上线" width="100%">

| | 部分 | 状态 |
| :-: | --- | --- |
| ✅ | 收集、AI 分析、看板、邮件 | 2026 年 8 月起在 Google Cloud 运行，9 月 2 日起为 1.1 版 |
| ✅ | 自动运行 | 工作日纽约时间上午 9:15 和下午 6:00 |
| 🚧 | 更可靠的异常检测 | 代码已完成，[还没有发布到云端](docs/operations/next-release.zh.md) |
| 🧪 | 准确度 | 用 150 条练习句测试过，还没有用标注好的真实帖子测试 |
| 🔒 | “立即收集”按钮 | 有意锁定，等到足够安全再开放 |

<sub>✅ 已上线 · 🚧 已做好但未上线 · 🧪 可用但证据还不够 · 🔒 有意关闭。上线状态以最近一次发布检查的记录为准，详见[当前状态](docs/status.zh.md)。</sub>

## 🔍 三个值得一看的地方

- **从设计上限制花费。** 每次最多收集 5 条帖子，最多花 0.05 美元。付费运行失败后不会自动重试。→ [运行手册](docs/operations/google-cloud-runbook.zh.md)
- **“金融专用”AI 反而输了。** 我比较了通用社交媒体模型和金融文本模型。在 105 条练习句上，通用模型答对 76%，金融模型只答对 61%，却更自信。→ [评测](docs/analysis/sentiment-evaluation.zh.md)
- **样本小就明说。** 五条帖子不等于“市场”，所以每个数字都注明依据多少条帖子，少于五条绝不报警。→ [异常检测](docs/analysis/anomaly-detection.zh.md)

## 🗂️ 仓库里有什么

| <a href="docs/README.zh.md"><img src="docs/assets/folder-docs.svg" alt="docs" width="140"></a> | <a href="src/stockpulse/README.zh.md"><img src="docs/assets/folder-src.svg" alt="src" width="140"></a> | <a href="deploy/README.zh.md"><img src="docs/assets/folder-deploy.svg" alt="deploy" width="140"></a> |
| :-: | :-: | :-: |
| **[`docs/`](docs/README.zh.md)**<br>工作原理、当前状态、分析方法、设计决定、历程 | **[`src/`](src/stockpulse/README.zh.md)**<br>程序本身，逐个文件说明 | **[`deploy/`](deploy/README.zh.md)**<br>在 Google Cloud 上运行所需的文件 |
| <a href="evaluations/README.zh.md"><img src="docs/assets/folder-evaluations.svg" alt="evaluations" width="140"></a> | <a href="tests/README.zh.md"><img src="docs/assets/folder-tests.svg" alt="tests" width="140"></a> | <a href="config/README.zh.md"><img src="docs/assets/folder-config.svg" alt="config" width="140"></a> |
| **[`evaluations/`](evaluations/README.zh.md)**<br>练习句和 AI 测试结果 | **[`tests/`](tests/README.zh.md)**<br>174 项自动检查 | **[`config/`](config/README.zh.md)**<br>设置模板和所需软件包清单 |

<a id="try-it"></a>

## ▶️ 试一试

需要 Python 3.11 或 3.12。下面的命令会在你自己的电脑上启动看板，刚开始是空的，不花钱。

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
stockpulse-api
```

然后打开 `http://localhost:8080`。更多命令见[程序说明](src/stockpulse/README.zh.md#commands)。

---

<sub>采用 [MIT 许可证](LICENSE)。StockPulse 是工程项目，仅供参考，不构成投资建议。</sub>
