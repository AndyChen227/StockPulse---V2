<p align="right"><a href="README.md"><img src="../../docs/assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../../README.zh.md) › [☁️ deploy](../README.zh.md) › 📦 containers</sub>

# 📦 两个程序包

容器就是把程序和它需要的一切打包在一起，像一份即食餐，在哪台机器上都一样能用。这里的每个文件是一个程序包的配方。

| 配方 | 里面有什么 | 在云端做什么 |
| --- | --- | --- |
| 🖥️ [`service.Dockerfile`](service.Dockerfile) | 看板，不含 AI，体积小、启动快 | 等待访问 |
| ⚙️ [`job.Dockerfile`](job.Dockerfile) | 完整流程，包括 AI 模型 | 每天启动两次，做完就停 |

在仓库最上层文件夹构建：

```powershell
docker build --file deploy/containers/service.Dockerfile --tag stockpulse-service .
docker build --file deploy/containers/job.Dockerfile --tag stockpulse-job .
```

密码、收集到的帖子和本地数据库绝不会放进程序包。详见[云端程序](../../docs/design/cloud-run.zh.md)。
