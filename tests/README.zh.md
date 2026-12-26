<p align="right"><a href="README.md"><img src="../docs/assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../README.zh.md) › 🧪 tests</sub>

# 🧪 自动检查

174 项小检查，确保改动不会弄坏原本正常的功能。它们使用编写的数据，从不花钱。

| 领域 | 文件 | 检查什么 |
| --- | --- | --- |
| 💬 收集与保存 | `test_collector` `test_storage` `test_repository` `test_postgres` `test_postgres_integration` `test_migration` | 限制有效，不重复保存，两种数据库表现一致 |
| 🧠 分析 | `test_sentiment` `test_evaluation` `test_topics` `test_anomaly` `test_signal_quality` `test_sample_context` | 标签、话题和报警都符合规则 |
| 📣 输出 | `test_api` `test_notifications` `dashboard.cjs` | 回答正确，邮件不重复，网页在电脑和手机上都能用 |
| ⚙️ 运行 | `test_main` `test_config` `test_pipeline` `test_actions` | 整个任务按顺序运行，付费按钮保持锁定 |
| ☁️ 云端与仓库 | `test_container_contract` `test_deployment` `test_repository_layout` | 云端文件安全，链接有效，中英文齐全 |

## ▶️ 如何运行

```powershell
python -m unittest discover -s tests
```

其中九项需要 PostgreSQL 数据库，在普通电脑上会跳过。

## 🤖 每次改动时

每个 PR 和主版本的每次更新，GitHub 都会运行 [`tests.yml`](../.github/workflows/tests.yml)：

| | 检查 |
| :-: | --- |
| 🐍 | 在 Python 3.11 和 3.12 上运行全部测试 |
| 🗄️ | 在真实的 PostgreSQL 17 上运行九项数据库检查 |
| 📦 | 构建并启动两个云端程序 |
| 🖥️ | 用浏览器以电脑和手机尺寸打开看板 |

它只做检查，不会向云端发布任何内容，也接触不到真实密码。
