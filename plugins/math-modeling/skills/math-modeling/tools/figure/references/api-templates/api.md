# Python 绘图工具

从项目目录运行时，将 `<SKILL_ROOT>/tools/figure/scripts/` 加入本次进程的 `PYTHONPATH`。以下按需导入，函数参数见对应源码。

| 需求 | 工具 |
|---|---|
| 设置字体和样式 | [setup_style](../../scripts/setup_style.py) 的 `setup_style(lang="zh")` 会更改 Matplotlib 全局配置，局部使用可包在 `with plt.rc_context():` 中 |
| 预设尺寸与颜色 | [style_constants](../../scripts/style_constants.py) 提供 `PALETTE`、`COLOR_SEQUENCE`、`publication_subplots(width="report")` |
| 对齐标签 | [layout_tools](../../scripts/layout_tools.py) 的 `finalize_figure(fig)` 调整布局，`add_panel_labels(fig, axes=[ax1, ax2])` 以点为单位偏移标签，见[布局示例](../design/common_patterns.md) |
| 文字与边界 | [visual_qa](../../scripts/visual_qa.py) 的 `audit_layout(fig)` 返回问题，`print_report(issues)` 输出报告 |
| 导出 | [export_figure](../../scripts/export_figure.py) 的 `export_figure(fig, basename, formats=...)` 自动建目录，返回写入路径。文件名前缀不含扩展名，省略格式会写 PDF、SVG、PNG 三种 |

## 独立重复的收敛轨迹示例

项目的 `runs.csv` 每行含迭代步 `step`、独立运行标识 `run`、目标值 `loss`。下面示例假设各运行有相同的记录步，按步计算中位数与四分位区间。缺测或不同终止时间需另选可比的汇总方式。

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from export_figure import export_figure
from visual_qa import audit_layout, print_report

runs = pd.read_csv("runs.csv")
wide = runs.pivot(index="step", columns="run", values="loss").sort_index()
if wide.empty or not np.isfinite(wide.to_numpy()).all():
    raise ValueError("核对缺测值和各次运行的记录步")
x = wide.index.to_numpy()
lo, mid, hi = np.quantile(wide.to_numpy(), [.25, .5, .75], axis=1)
fig, ax = plt.subplots(figsize=(5, 3), layout="constrained")
ax.plot(x, mid, label=f"Median ({wide.shape[1]} runs)")
ax.fill_between(x, lo, hi, alpha=.2, label="25–75%")
ax.set(xlabel="Iteration", ylabel="Loss")
ax.legend()
print_report(audit_layout(fig))
export_figure(fig, "figures/loss", formats=["png"], dpi=300, tight=False)
plt.close(fig)
```

固定物理尺寸时设置 `tight=False` 或传 `size_inches=(宽, 高)`。该导出函数把 SVG 文字保留为可编辑文本，显示依赖目标环境的字体。若需要转路径，可另用 `plt.rc_context({"svg.fonttype": "path"})` 配合 `fig.savefig`。
