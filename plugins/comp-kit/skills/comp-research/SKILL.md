---
name: comp-research
description: 数据与算法竞赛（Kaggle、天池等）的建仓、规则整理、基线与校验脚手架、实验设计和记录、验证集划分、泄漏排查与分数诊断、线上兑现率复盘及答辩。实际提交与回执用 comp-submit。
---

# 竞赛研究

从当前问题和已有产物入手。整理规则、记录实验或复盘时，无需启动训练或投递。

- **建仓**时沿用项目布局，按需取用 [AGENTS.md](references/AGENTS.md.template) 和[规则与数据模板](references/docs-templates.md)。核对当届评分方向、最终取分方式、外部数据限制和冻结时间。校验器可用官方样例和反例测试。
- **设计验证集**时模拟预测时能获得的信息，[核对来源组和时间边界](references/data-audit-checklist.md)，防止同源副本跨折。按官方口径重算指标，逐折 F1 的平均值可能偏离总体 F1。
- **实验**按决策目标选择[对照与判据](references/gate-design.md)，在[记录](references/experiment-log-template.md)里保留配置、结果和依据。分数停滞或线上线下背离时可查[诊断案例](references/diagnosis-playbook.md)。
- **复盘与答辩**时，用可比的结果和回执解释收益、代价及适用条件，区分证伪与证据不足。见[复盘示例](references/retrospective-template.md)。

按需使用[泄漏探针](assets/leak_probe.py)、[按组配对重采样](assets/paired_bootstrap.py)、[单步分差与预测变化](references/resolution-and-exposure.md)。如已安装 `comp-submit`，可定制其中的 `check_submission.py` 和 `gate_candidate.py`。线上投递另需授权。
