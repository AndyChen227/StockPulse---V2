<p align="right"><a href="sentiment-evaluation.md"><img src="../assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../../README.zh.md) › [🧭 文档](../README.zh.md) › [🔬 分析方法](README.zh.md) › 🎯 情绪判断评测</sub>

# 🎯 情绪判断评测

> 💡 **一句话说明**：我让两个 AI 模型读同一批例句，看谁更常正确判断“看多”“中性”“看空”，然后采用更好的那个。

## V2 数据集说明

`evaluations/finance_sentiment_v2.jsonl` 将评审集扩展为 150 条金融语境合成样例：Bullish、Neutral、Bearish 各 50 条。它保留 V1 的 36 条样例，并将金融 `topic`、语言难点 `challenge`、审核难度 `difficulty` 和评估用途 `split` 分开记录。数据包含 105 条开发样例和 45 条按标签平衡的保留样例。由于文件及标签公开，`held_out` 仅表示日常调试时不使用，并不等同于保密、不会被污染的最终测试集。

可使用 `--split development` 或 `--split held_out` 单独运行相应部分。V1 保持不变，因此已发布的数据哈希和模型基线仍可复现。

### V2 开发集基线

固定的 Twitter-RoBERTa 模型在 105 条开发样例上取得 76.2% Accuracy 和 76.1% Macro F1（正确 80 条，错误 25 条）。Bullish Recall 为 68.6%，Neutral Recall 为 97.1%，Bearish Recall 为 62.9%。其中 20 条有方向消息被弱化成 Neutral，说明主要失败模式仍是方向漏检。开发集中的 4 条讽刺样例全部答错，9 条交易俚语样例错了 5 条。本轮刻意没有运行 45 条保留样例。

同一开发集也使用固定 revision 的 ProsusAI FinBERT 进行了评估。其 Accuracy 为 61.0%，Macro F1 为 61.2%，并产生 13 次 Bullish/Bearish 严重方向反转。尽管准确率更低，它的平均置信度却达到 81.0%。因此，在这两个候选模型中，Twitter-RoBERTa 仍然是相对更安全的基线。

| 模型 | Accuracy | Macro F1 | 方向反转 | 平均置信度 |
|---|---:|---:|---:|---:|
| Twitter-RoBERTa | **76.2%** | **76.1%** | **4** | 72.1% |
| ProsusAI FinBERT | 61.0% | 61.2% | 13 | **81.0%** |

对 Twitter-RoBERTa 的 4 条方向反转进行了人工复核：一条明确表示支撑守住后抄底，两条通过讽刺批评重复优惠，一条认为增长放缓时的估值仍假设完美执行。这些正确标签均有充分依据，因此没有为了提高模型分数而修改标签。

机器可读的结果保存在 `evaluations/results/twitter-roberta-v2-development.json` 和 `evaluations/results/prosus-finbert-v2-development.json`。45 条保留样例仍未评测。


> 状态：临时的金融语境基线
>
> 数据集：`evaluations/finance_sentiment_v1.jsonl`
>
> 最近评估：2026-08-16

## 用途

当前模型针对通用社交媒体情绪训练，但 StockPulse 需要识别金融方向。语气正面的句子不一定偏多，包含负面词的句子也不一定偏空。本评估提供一套可复现检查，用于判断模型输出是否适合进入异常检测和 Dashboard。

基准衡量的是**完整消息表达的方向**：

- `Bullish`：作者表达正面的投资、业务、需求、价格或未来观点；
- `Neutral`：消息属于事实陈述、平衡观点、不确定表达、问题，或没有明确方向；
- `Bearish`：作者表达负面的投资、业务、需求、价格、风险或未来观点。

标签只描述消息方向，不判断陈述是否真实，也不预测股票会上涨还是下跌。

## V1 数据集

第一版受 Git 跟踪的数据集包含 36 条人工编写的原创样例：

- 12 条 Bullish；
- 12 条 Neutral；
- 12 条 Bearish；
- 覆盖基本面、需求、运营、分析师行动、监管、竞争、价格观察、混合证据、否定、不确定性和交易语言。

这些句子是合成数据，不包含私人信息。规模刻意保持在可以逐行审查的范围内，因此 V1 可复现，但不足以证明生产质量。

## 固定模型基线

模型：`cardiffnlp/twitter-roberta-base-sentiment-latest`

Revision：`3216a57f2a0d9c45a2e6c20157c20c49fb4bf9c7`

置信度阈值：`0.60`

| 指标 | 结果 |
|---|---:|
| 样例数 | 36 |
| 正确数 | 32 |
| 准确率 | 88.9% |
| Macro F1 | 89.2% |
| 平均置信度 | 75.0% |
| 低置信度预测 | 5 |
| 低置信度准确率 | 80.0% |
| 较高置信度准确率 | 90.3% |

逐标签结果：

| 期望标签 | Precision | Recall | F1 | 主要错误 |
|---|---:|---:|---:|---|
| Bullish | 100.0% | 83.3% | 90.9% | 2 条被预测为 Neutral |
| Neutral | 75.0% | 100.0% | 85.7% | 吸收了 4 条有方向样例 |
| Bearish | 100.0% | 83.3% | 90.9% | 2 条被预测为 Neutral |

四个错误都是有方向的消息被判为 Neutral：

- 强劲需求与不断增长的积压订单；
- 如果指引成立，可能出现轧空；
- Sell 下调评级并降低目标价；
- 竞争对手取得份额，而 Tesla 通过折扣销售车辆。

四个错误中有三个高于当前 `0.60` 阈值，因此单靠置信度阈值无法识别所有错误。包含精确数据集哈希和每条错误的机器可读基线保存在 `evaluations/results/twitter-roberta-v1.json`。

## 金融模型对比

同一组 36 条样例也使用固定 revision
`4556d13015211d73dccd3fdd39d39232506f3e43` 的 [ProsusAI FinBERT](https://huggingface.co/ProsusAI/finbert) 进行了评估。模型卡说明它在金融语料上继续训练，并使用 Financial PhraseBank 微调；对应的 [FinBERT 论文](https://arxiv.org/abs/1908.10063) 解释了金融领域语言模型的动机。

| 模型 | 准确率 | Macro F1 | 方向反转 | 错误数 |
|---|---:|---:|---:|---:|
| Twitter-RoBERTa 基线 | **88.9%** | **89.2%** | **0** | **4** |
| ProsusAI FinBERT | 69.4% | 69.5% | 2 | 11 |

FinBERT 在这组社交投资者基准上表现更差：它把五条 Neutral 判为 Bearish，并产生两次严重方向反转。尽管准确率更低，它的平均置信度更高，说明高置信度本身并不等于更安全。

决策：**不使用 ProsusAI FinBERT 替换当前适配器**。继续把 Twitter-RoBERTa 作为实验基线，同时扩充评估集。这只是针对当前基准的结论，并不表示 FinBERT 普遍更差；它更接近正式金融文本，而不是 Stocktwits 风格语言。

FinBERT 模型卡元数据目前没有声明许可证。即使未来基准支持它，在生产使用前仍需澄清许可证。完整结果保存在 `evaluations/results/prosus-finbert-v1.json`。

## 结果解读

固定模型是一个有价值的实验基线。在这组数据中，它没有把 Bullish 反转成 Bearish，也没有把 Bearish 反转成 Bullish；主要失败模式是漏检，即把有金融方向的表达当成 Neutral。

该结果**不能证明生产就绪**，原因包括：

- 36 条样例不足以形成稳定估计；
- 样例是合成文本，不代表真实 Stocktwits 分布；
- 初始标签由一人创建，未知标注者间一致性；
- 讽刺、Emoji、残缺帖子、Ticker 俚语、垃圾内容和快速变化叙事覆盖不足；
- 模型选择应使用没有被重复调参污染的保留测试集。

## 异常检测前的验收门槛

在让情绪直接驱动异常告警前，StockPulse 应：

1. 扩充到至少 150 条经过复核、覆盖所需类别的样例；
2. 在许可范围内加入去标识化或安全保存的真实消息模式；
3. 由第二位人工复核含糊和混合方向标签；
4. 把最终保留测试集与开发样例分开；
5. 定义逐标签最低召回率和校准目标；
6. 在许可证与维护状态可接受时，对比更多金融或社交金融候选模型；
7. 通过新的分析版本记录每次规则或校准变化。

在达到门槛前，Dashboard 情绪应标记为实验性，并显示模型版本与置信度背景。

## 复现

安装可选 AI 依赖，然后运行：

```powershell
$env:PYTHONPATH = "src"
python -m stockpulse.evaluation `
  --json-output evaluations/results/twitter-roberta-v1.json
```

第一次没有缓存的运行可能下载公开模型。该命令不会联系 Apify，也不会消耗 Apify 额度。
