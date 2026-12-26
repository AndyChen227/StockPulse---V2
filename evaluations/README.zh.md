<p align="right"><a href="README.md"><img src="../docs/assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../README.zh.md) › 🎯 evaluations</sub>

# 🎯 AI 的考试

在让 AI 处理真实帖子之前，我先给它考试：使用已经知道正确答案的句子。

| | 通用社交媒体 AI ✅ 采用 | 金融 AI |
| --- | :-: | :-: |
| 答对 | **76.2%** | 61.0% |
| 答成完全相反 | **4 次** | 13 次 |
| 平均自信程度 | 72.1% | 81.0% |

<sub>105 条练习句，2026 年 9 月。另有 45 条留出未用。所有句子都是为测试编写的，不是真实帖子。</sub>

## 📄 文件

| 文件 | 是什么 |
| --- | --- |
| [`finance_sentiment_v2.jsonl`](finance_sentiment_v2.jsonl) | 当前考卷：150 句，每种答案 50 句 |
| [`finance_sentiment_v1.jsonl`](finance_sentiment_v1.jsonl) | 第一份考卷：36 句 |
| [`results/`](results/) | 批改结果：分数和每一处错误 |

`results/` 里的 `twitter-roberta` 是通用模型，`prosus-finbert` 是金融模型。已发布的考卷不再修改，有变化就用新版本号，这样旧分数仍可比较。

详细内容：[情绪判断评测](../docs/analysis/sentiment-evaluation.zh.md)。
