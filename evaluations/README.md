<p align="right"><a href="README.zh.md"><img src="../docs/assets/lang-en.svg" alt="English · 切换到中文" height="34"></a></p>

<sub>[🏠 Home](../README.md) › 🎯 evaluations</sub>

# 🎯 The AI's exam

Before trusting an AI with real posts, I give it an exam: sentences whose correct answer is already known.

| | General social-media AI ✅ used | Finance AI |
| --- | :-: | :-: |
| Correct answers | **76.2%** | 61.0% |
| Said the exact opposite | **4 times** | 13 times |
| Average confidence | 72.1% | 81.0% |

<sub>105 practice sentences, September 2026. 45 more are kept aside and have not been used. All sentences were written for this test; none are real posts.</sub>

## 📄 Files

| File | What it is |
| --- | --- |
| [`finance_sentiment_v2.jsonl`](finance_sentiment_v2.jsonl) | The current exam: 150 sentences, 50 for each answer |
| [`finance_sentiment_v1.jsonl`](finance_sentiment_v1.jsonl) | The first exam: 36 sentences |
| [`results/`](results/) | The graded exams: scores and every mistake |

In `results/`, `twitter-roberta` is the general model and `prosus-finbert` the finance model. A published exam is never edited; a change gets a new version number so old scores stay comparable.

Read more: [Sentiment evaluation](../docs/analysis/sentiment-evaluation.md).
