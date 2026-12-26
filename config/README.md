<p align="right"><a href="README.zh.md"><img src="../docs/assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../README.md) › ⚙️ config</sub>

# ⚙️ Settings and packages

| File | What it is | When you need it |
| --- | --- | --- |
| [`env.example`](env.example) | A list of all settings with harmless example values | Copy it to a file named `.env` in the top folder and fill in your own values |
| [`requirements/base.txt`](requirements/base.txt) | Packages for the Dashboard and collecting | Always |
| [`requirements/ai.txt`](requirements/ai.txt) | The above plus the AI packages (large) | To judge the mood on your computer |
| [`requirements/postgres.txt`](requirements/postgres.txt) | The basics plus the cloud-database packages | For the automatic tests |

```powershell
python -m pip install -r config/requirements/postgres.txt
```

> 🔑 Real passwords and keys belong only in `.env`, which Git ignores. Never put them in `env.example`.

The versions here must match those in [`pyproject.toml`](../pyproject.toml).
