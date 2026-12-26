<p align="right"><a href="README.zh.md"><img src="../../docs/assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../../README.md) › 💻 Code</sub>

# 💻 The program

All of StockPulse's own code is in this folder. It is written in Python; the web page uses HTML, CSS and JavaScript.

```mermaid
flowchart LR
    C["💬 collector"] --> V["🧹 validation"] --> S["🧠 sentiment · topics"] --> A["🚨 anomaly"]
    A --> N["✉️ notifications"]
    A --> R[("🗄️ repository")] --> P["🔌 api"] --> W["🖥️ web"]
```

## 🗺️ File by file

### 🚪 Ways in

| File | What it does |
| --- | --- |
| [`main.py`](main.py) | Text commands, such as "analyze" or "show history" |
| [`api.py`](api.py) | The web server: answers the Dashboard's questions |
| [`pipeline.py`](pipeline.py) | The twice-daily job: runs every step in order |

### 💬 Collect and check

| File | What it does |
| --- | --- |
| [`collector/`](collector/README.md) | Fetches the posts, with a cost limit |
| [`validation.py`](validation.py) | Rejects incomplete or broken posts |
| [`sample_context.py`](sample_context.py) | Says how small a sample is, and whether data is overdue |

### 🧠 Understand

| File | What it does |
| --- | --- |
| [`sentiment.py`](sentiment.py) | Runs the AI model that judges the mood |
| [`model_cache.py`](model_cache.py) | Downloads one fixed version of that model in advance |
| [`topics.py`](topics.py) | Finds the topic of a post by known words |
| [`anomaly.py`](anomaly.py) | Compares a day with recent weeks and explains the difference |

### 🗄️ Remember

| File | What it does |
| --- | --- |
| [`repository.py`](repository.py) | The common rules every database here must follow |
| [`storage.py`](storage.py) | Database on my own computer (SQLite) |
| [`postgres.py`](postgres.py) | Connection to the cloud database |
| [`postgres_repository.py`](postgres_repository.py) | Reading and writing in the cloud database |
| [`migration.py`](migration.py) | Copies old data from the computer to the cloud |

### 📣 Show and tell

| File | What it does |
| --- | --- |
| [`web/`](web/README.md) | The Dashboard page |
| [`notifications.py`](notifications.py) | Writes and sends emails, never the same one twice |
| [`actions.py`](actions.py) | The safety lock for the "collect now" button |

### 🔧 Settings and quality

| File | What it does |
| --- | --- |
| [`config.py`](config.py) | Reads the settings and refuses unsafe ones |
| [`evaluation.py`](evaluation.py) | Gives the AI its exam |
| [`quality_review.py`](quality_review.py) | Prepares posts for human review and tries out other limits |

<a id="commands"></a>

## ▶️ Commands

Run these after installing (see the [front page](../../README.md#try-it)).

| Command | What happens | Costs money? |
| --- | --- | :-: |
| `stockpulse-api` | Opens the Dashboard at `http://localhost:8080` | No |
| `stockpulse` | Shows the current limits without collecting | No |
| `stockpulse --runs` | Lists past runs | No |
| `stockpulse --analyze` | Judges the mood of stored posts (needs the AI packages) | No |
| `stockpulse --analyze-topics` | Adds missing topic labels | No |
| `stockpulse --replay-anomalies` | Repeats the anomaly check on stored days | No |
| `stockpulse --collect` | Collects up to 5 new posts | 💸 Up to $0.05 |

To install the AI and cloud-database packages as well: `python -m pip install -e ".[ai,postgres]"`.

On your own computer, the database is saved as `data/stockpulse.db` and raw posts in `data/raw/`. The program creates the `data/` folder itself, and Git ignores it, so collected posts are never published.
