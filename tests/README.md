<p align="right"><a href="README.zh.md"><img src="../docs/assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../README.md) › 🧪 tests</sub>

# 🧪 Automatic checks

174 small checks make sure a change does not break something that already worked. They use made-up data and never spend money.

| Area | Files | What is checked |
| --- | --- | --- |
| 💬 Collecting and storing | `test_collector` `test_storage` `test_repository` `test_postgres` `test_postgres_integration` `test_migration` | Limits hold, nothing is saved twice, both databases behave the same |
| 🧠 Analysis | `test_sentiment` `test_evaluation` `test_topics` `test_anomaly` `test_signal_quality` `test_sample_context` | Labels, topics and alarms follow the written rules |
| 📣 Output | `test_api` `test_notifications` `dashboard.cjs` | Correct answers, no duplicate emails, the page works on computer and phone |
| ⚙️ Running | `test_main` `test_config` `test_pipeline` `test_actions` | The whole job runs in order; the paid button stays locked |
| ☁️ Cloud and repository | `test_container_contract` `test_deployment` `test_repository_layout` | Cloud files are safe; links and both languages are complete |

## ▶️ Run them

```powershell
python -m unittest discover -s tests
```

Nine checks need a PostgreSQL database and are skipped on a normal computer.

## 🤖 On every change

GitHub runs [`tests.yml`](../.github/workflows/tests.yml) for each pull request and each update of the main version:

| | Check |
| :-: | --- |
| 🐍 | All tests on Python 3.11 and 3.12 |
| 🗄️ | The nine database checks on a real PostgreSQL 17 |
| 📦 | Builds both cloud programs and starts them |
| 🖥️ | Opens the Dashboard in a browser at computer and phone size |

It only checks. It never publishes anything to the cloud and has no access to real passwords.
