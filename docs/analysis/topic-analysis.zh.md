<p align="right"><a href="topic-analysis.md"><img src="../assets/lang-zh.svg" alt="中文 · Switch to English" height="34"></a></p>

<sub>[🏠 首页](../../README.zh.md) › [🧭 文档](../README.zh.md) › [🔬 分析方法](README.zh.md) › 🏷️ 话题分析</sub>

# 🏷️ 话题分析

> 💡 **一句话说明**：通过查找已知词语，把每条消息归到“交付”“财报”“自动驾驶”等主题，所以每个标签都能说清理由。

> 状态：可解释的 V1 实现
>
> 话题版本：`1:tsla-keywords-2026-09`

## 用途

情绪只说明方向，不说明原因。StockPulse 话题分析使用可以人工复核的类别，帮助 Dashboard 解释变化是否与交付、利润率、自动驾驶、监管、竞争或其他主题有关。

话题输出支持多标签，并与消息和情绪结果分开存储。修改分类体系会创建新的话题版本，绝不会静默改写旧结果。

## V1 话题体系

| 话题 | 示例概念 |
|---|---|
| Deliveries & Demand | 交付、订单、需求、库存、折扣 |
| Earnings & Margins | 财报、收入、利润率、现金流、指引 |
| Price Action | 目标价、支撑、阻力、上涨、抛售、轧空 |
| Autonomy & FSD | FSD、Autopilot、自动驾驶、自治 |
| Robotaxi | Robotaxi、Cybercab、网约车 |
| Energy | Megapack、Powerwall、太阳能、储能和利润率 |
| Regulation & Safety | 监管、调查、召回、安全、批准 |
| Competition | 竞争对手、市场份额、BYD、Rivian、传统车企 |
| Manufacturing & Supply | 工厂、产量、供应链、电池、爬坡 |
| Leadership & Governance | Elon Musk、高管、董事会、治理、股东大会 |
| Other | 没有匹配任何受跟踪词语 |

每条已保存话题分配都包含：

- 话题名称；
- 相对于该消息最强话题的标准化分数；
- 精确命中的词语；
- 该话题在消息中的排名；
- 话题分析版本；
- 分析时间戳。

当前实现每条消息最多返回三个话题。短语和单词边界可避免把 `boardwalk` 中的 `board` 等子字符串误判为话题命中。

## 代表消息规则

StockPulse 不生成或改写代表帖子，而是确定性地选择已保存的原始消息，保留正文和原始 URL。

一个精确话题的候选消息按以下顺序排序：

1. 话题匹配分数；
2. AI 情绪置信度；
3. 有上限处理的作者关注者数量；
4. 发布时间；
5. 作为稳定最终排序键的消息 ID。

这是相关性启发式规则，不是可信度评分。关注者数量不能证明内容真实或优质，Dashboard 也不得把选中的消息当成已经核实的事实。

## 本地工作流

话题分析需要已经使用当前情绪版本处理过的消息。

```powershell
$env:PYTHONPATH = "src"

# 只分析缺少当前话题版本的消息。
python -m stockpulse.main --analyze-topics

# 在固定上限内替换当前话题版本。
python -m stockpulse.main --reanalyze-topics --topic-limit 100

# 查看话题计数。
python -m stockpulse.main --topic-stats

# 查看按 UTC 日期分组的话题与情绪指标。
python -m stockpulse.main --topic-history

# 查看最多三条代表消息及其来源链接。
python -m stockpulse.main --representatives "Robotaxi"
```

这些命令只在本地工作，永远不会联系 Apify。

历史查询按 UTC 日期和话题各返回一行。每行包含消息数、Bullish/Neutral/Bearish 数、平均 AI 置信度、平均话题分数，以及从 `-1.0` 到 `1.0` 的情绪分数。仓库契约还支持可选的包含式起止日期，让 API 可以读取有界图表范围，而不必加载全部历史。

## 已知限制与下一步验证

V1 刻意保持透明，但有以下重要限制：

- 关键词规则会漏掉分类体系中没有的同义词和新叙事；
- 命中词语不代表该词一定是消息的主要主题；
- 话题层不会理解否定或引用文本；
- 尚未在有代表性的真实消息样本上测量体系覆盖率；
- `Other` 可能隐藏正在出现的新话题；
- 代表消息排序偏向置信度高、话题相关、作者关注者多且较新的消息，但不衡量事实可靠性。

在使用话题输出解释异常前，应复核标注样本、测量逐话题 Precision 和 Recall、检查 `Other`，并为每次分类体系调整创建新版本。
