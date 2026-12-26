<p align="right"><a href="README.zh.md"><img src="../../docs/assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../../README.md) › [☁️ deploy](../README.md) › 📦 containers</sub>

# 📦 Two packages

A container is a program packed together with everything it needs, like a ready meal: it works the same on any machine. Each file here is the recipe for one package.

| Recipe | What is inside | What it does in the cloud |
| --- | --- | --- |
| 🖥️ [`service.Dockerfile`](service.Dockerfile) | The Dashboard, without AI. Small and quick to start | Waits for visitors |
| ⚙️ [`job.Dockerfile`](job.Dockerfile) | The whole chain including the AI model | Wakes up twice a day, works, stops |

Build them from the top folder of the repository:

```powershell
docker build --file deploy/containers/service.Dockerfile --tag stockpulse-service .
docker build --file deploy/containers/job.Dockerfile --tag stockpulse-job .
```

Passwords, collected posts and local databases never go into a package. More: [Cloud programs](../../docs/design/cloud-run.md).
