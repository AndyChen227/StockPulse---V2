<p align="right"><a href="README.md"><img src="../docs/assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../README.zh.md) › ⚙️ config</sub>

# ⚙️ 设置和软件包

| 文件 | 是什么 | 什么时候需要 |
| --- | --- | --- |
| [`env.example`](env.example) | 全部设置的清单，只含无害的示例值 | 复制到最上层文件夹并命名为 `.env`，再填入自己的值 |
| [`requirements/base.txt`](requirements/base.txt) | 看板和收集所需的软件包 | 总是需要 |
| [`requirements/ai.txt`](requirements/ai.txt) | 以上内容加 AI 软件包（较大） | 在自己电脑上判断情绪时 |
| [`requirements/postgres.txt`](requirements/postgres.txt) | 基础内容加云端数据库软件包 | 运行自动测试时 |

```powershell
python -m pip install -r config/requirements/postgres.txt
```

> 🔑 真正的密码和密钥只能放在 `.env` 里，Git 会忽略它。不要写进 `env.example`。

这里的版本号必须与 [`pyproject.toml`](../pyproject.toml) 保持一致。
