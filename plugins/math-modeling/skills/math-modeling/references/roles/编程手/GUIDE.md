# 求解诊断与复现

大规模求解前可用小实例核对单位与约束。需要复现时记录实际输入、配置和命令，重跑并核对关键数值。

## 可选的输入清单

从项目目录执行，`<SCRIPTS>` 指本指南旁的 [scripts](scripts/)。按需查阅 [MATLAB](references/MATLAB规范.md) 或检查环境，例如 `python "<SCRIPTS>/check_env.py" --features data optimization`。

```bash
python "<SCRIPTS>/repro_manifest.py" --project-root . \
  --input data/input.csv --seed 42 --parameters '{"alpha":0.1}' \
  --command "python solve.py --seed 42" --package numpy --package scipy
python "<SCRIPTS>/repro_manifest.py" --project-root . --verify
```

默认清单为 `results/复现清单.json`。可多次传 `--input` 记录数据、代码与配置，路径按执行目录解析，清单保存绝对路径。确定性求解可省略种子。`--verify` 仅读取清单，逐一核对文件大小与 SHA-256，缺输入、文件变更或丢失时退出非零。环境和数值是否可复现仍需实际重跑核对。

## 按故障选择诊断

| 现象 | 排查方向 |
|---|---|
| 指数溢出、概率连乘下溢 | 对数域运算、log-sum-exp，检查极值输入 |
| 病态矩阵、数值对扰动敏感 | 对比条件数、残差和输入精度，检查量纲及尺度。更改正则项会改变模型假设 |
| 优化结果异常 | 检查求解状态、最优间隙、约束残差，按原始单位复算目标。非凸问题可比较多初值 |
| 运行成本过高 | 先测小例和内存峰值。若采用抽样或近似求解，标明范围、偏差与未验证部分 |
| 结果表与输入错位 | 复核工作簿表头、首末行、样本数和索引对齐，保留输入及原始公式 |
