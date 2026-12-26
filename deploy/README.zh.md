<p align="right"><a href="README.md"><img src="../docs/assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../README.zh.md) › ☁️ deploy</sub>

# ☁️ 在云端运行

这些文件描述 StockPulse 如何在 Google Cloud 上运行。它们只是模板，放在这里不会改变云端的任何东西。

```mermaid
flowchart LR
    A["📝 我的设置<br/>经过我批准"] --> B["🧾 render.py<br/>检查并填写"] --> C["📄 完成的文件"] --> D["🙋 我手动应用"] --> E["☁️ Google Cloud"]
```

| 文件 | 是什么 |
| --- | --- |
| 📦 [`containers/`](containers/README.zh.md) | 打包两个云端程序的配方 |
| 📝 [`config.example.json`](config.example.json) | 设置示例：项目、区域、时间 |
| 🧾 [`render.py`](render.py) | 检查设置并填写模板，不需要联网 |
| 🖥️ [`service.yaml.tmpl`](service.yaml.tmpl) | 看板的模板 |
| ⚙️ [`job.yaml.tmpl`](job.yaml.tmpl) | 每天两次的任务的模板 |

> [!IMPORTANT]
> 这里的代码比云端运行的版本新。下一次发布前，必须给历史消息补上新版话题标签，并重跑异常检测：[先做什么](../docs/status.zh.md#before-release)。

## 🧾 准备文件

把 `config.example.json` 复制到仓库之外的位置，填入真实值；只有全部内容都经过批准后，才把 `approval_recorded` 设为 `true`。然后运行：

```powershell
python deploy/render.py C:\secure\stockpulse-deployment.json
```

结果写入 `build/deployment`（Git 会忽略）：两个填好的模板、每天两次运行各一个定时脚本，以及一份校验清单。

遇到有风险的情况，`render.py` 会停下：以后可能变化的程序版本、没有版本号的密码、未批准的区域，或错误的时间。

## 🔐 谁能拿到哪个密码

| 程序 | 数据库 | 收集（Apify） | 邮件 |
| --- | :-: | :-: | :-: |
| 🖥️ 看板 | ✅ | – | – |
| ⚙️ 每天两次的任务 | ✅ | ✅ | ✅ |

密码本身保存在 Google 的 Secret Manager 里，绝不写进这些文件。

## ✉️ 测试邮件

下面的命令会发送一封标有 `[TEST]` 的邮件，不收集帖子，也不碰数据库。把 `anomaly` 换成 `failure` 可以测试另一种。

```powershell
gcloud run jobs execute stockpulse-daily-pipeline --project stockpulse-production --region us-west1 --args=--test-notification,anomaly --wait
```

把文件应用到云端是单独的步骤，请按[运行手册](../docs/operations/google-cloud-runbook.zh.md)操作。
