# Architecture decision records / 架构决策记录

[English](#english) · [简体中文](#简体中文)

## English

Architecture decision records (ADRs) preserve choices that should remain
understandable after the implementation changes. Use sequential names such as
`0002-short-decision-name.md` and record context, the decision, alternatives,
consequences, and status. Do not rewrite accepted history; supersede it with a
new ADR.

Current records:

- [`0001-cloud-datastore.md`](0001-cloud-datastore.md) explains why Cloud SQL
  for PostgreSQL is the production source of truth.
- [`0002-parallel-aws-deployment.md`](0002-parallel-aws-deployment.md) records
  why AWS is added inside the same repository with collection disabled by
  default.

---

## 简体中文

架构决策记录（ADR）用于保存即使实现变化后仍需理解的重要选择。文件按
`0002-short-decision-name.md` 形式顺序编号，并记录背景、决策、备选方案、
后果和状态。不要改写已接受的历史；应创建新的 ADR 取代旧决策。

当前记录：

- [`0001-cloud-datastore.md`](0001-cloud-datastore.md) 说明为什么生产事实来源
  选择 Cloud SQL for PostgreSQL；
- [`0002-parallel-aws-deployment.md`](0002-parallel-aws-deployment.md) 记录为什么
  在同一个仓库中增加 AWS，并默认禁用采集。
