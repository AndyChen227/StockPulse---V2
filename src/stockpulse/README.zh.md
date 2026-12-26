<p align="right"><a href="README.md"><img src="../../docs/assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../../README.zh.md) › 💻 代码</sub>

# 💻 程序

StockPulse 自己的代码都在这个文件夹里。程序用 Python 编写，网页使用 HTML、CSS 和 JavaScript。

```mermaid
flowchart LR
    C["💬 collector<br/>收集"] --> V["🧹 validation<br/>检查"] --> S["🧠 sentiment · topics<br/>情绪和话题"] --> A["🚨 anomaly<br/>异常"]
    A --> N["✉️ notifications<br/>邮件"]
    A --> R[("🗄️ repository<br/>保存")] --> P["🔌 api<br/>接口"] --> W["🖥️ web<br/>网页"]
```

## 🗺️ 逐个文件说明

### 🚪 入口

| 文件 | 作用 |
| --- | --- |
| [`main.py`](main.py) | 文字命令，例如“分析”“显示历史” |
| [`api.py`](api.py) | 网页服务器，回答看板的问题 |
| [`pipeline.py`](pipeline.py) | 每天两次的任务，按顺序执行所有步骤 |

### 💬 收集与检查

| 文件 | 作用 |
| --- | --- |
| [`collector/`](collector/README.zh.md) | 抓取帖子，带花费上限 |
| [`validation.py`](validation.py) | 拒绝不完整或损坏的帖子 |
| [`sample_context.py`](sample_context.py) | 说明样本有多小，以及数据是否过期 |

### 🧠 理解

| 文件 | 作用 |
| --- | --- |
| [`sentiment.py`](sentiment.py) | 运行判断情绪的 AI 模型 |
| [`model_cache.py`](model_cache.py) | 提前下载固定版本的模型 |
| [`topics.py`](topics.py) | 用已知词语找出帖子话题 |
| [`anomaly.py`](anomaly.py) | 把某一天和最近几周比较并解释差别 |

### 🗄️ 保存

| 文件 | 作用 |
| --- | --- |
| [`repository.py`](repository.py) | 所有数据库都要遵守的共同规则 |
| [`storage.py`](storage.py) | 自己电脑上的数据库（SQLite） |
| [`postgres.py`](postgres.py) | 连接云端数据库 |
| [`postgres_repository.py`](postgres_repository.py) | 读写云端数据库 |
| [`migration.py`](migration.py) | 把旧数据从电脑复制到云端 |

### 📣 展示与通知

| 文件 | 作用 |
| --- | --- |
| [`web/`](web/README.zh.md) | 看板网页 |
| [`notifications.py`](notifications.py) | 编写并发送邮件，同一封不会发两次 |
| [`actions.py`](actions.py) | “立即收集”按钮的安全锁 |

### 🔧 设置与质量

| 文件 | 作用 |
| --- | --- |
| [`config.py`](config.py) | 读取设置并拒绝不安全的配置 |
| [`evaluation.py`](evaluation.py) | 给 AI 考试 |
| [`quality_review.py`](quality_review.py) | 准备供人工复核的帖子，试算其他界限 |

<a id="commands"></a>

## ▶️ 命令

安装后运行（安装方法见[首页](../../README.zh.md#try-it)）。

| 命令 | 会发生什么 | 花钱吗？ |
| --- | --- | :-: |
| `stockpulse-api` | 在 `http://localhost:8080` 打开看板 | 否 |
| `stockpulse` | 只显示当前限制，不收集 | 否 |
| `stockpulse --runs` | 列出过去的运行 | 否 |
| `stockpulse --analyze` | 判断已保存帖子的情绪（需要 AI 软件包） | 否 |
| `stockpulse --analyze-topics` | 补上缺少的话题标签 | 否 |
| `stockpulse --replay-anomalies` | 对已保存的日期重跑异常检测 | 否 |
| `stockpulse --collect` | 收集最多 5 条新帖子 | 💸 最多 0.05 美元 |

如需安装 AI 和云端数据库软件包：`python -m pip install -e ".[ai,postgres]"`。

在自己的电脑上，数据库保存为 `data/stockpulse.db`，原始帖子保存在 `data/raw/`。`data/` 文件夹由程序自动创建，Git 会忽略它，所以收集到的帖子不会被公开。
