# 多面板与标注

让每个面板补充一种证据。比如用堆叠柱表示分量占比，再用散点检查分量关系。把同一占比换成热力图容易重复信息。如果关心各组偏差，可以按指标计算 Z 分数，标明参考总体并处理零方差。组成数据的分量受总和约束，相关性可能来自这个约束。

## 布局示例

以下做法来自对 Nature 系列图例的观察与 [figures4papers](https://github.com/ChenLiu-1996/figures4papers) 的布局参考，可按内容取舍。

| 图中证据 | 可选布局 |
|---|---|
| 方法机制与验证 | 流程图跨栏，下方对照预测与残差。变量符号、方法颜色和图注一致 |
| 图像与统计量 | 主图旁排局部放大与定量对照。注明原始来源、裁切与比例尺 |
| 密集类别或消融 | 保留跨面板的顺序、尺度和方法编码。背景变化大时可给直接标注加描边，灰度打印可用纹理或线型 |
| 多条曲线 | 在末端直接标名，或按系列去重做共享图例。若面板中系列不同，核对图例是否漏项 |

用 Matplotlib 排列不等宽面板时可给主图单独一列。显式传入数据轴能避免把色条、图例轴计入编号。

```python
import matplotlib.pyplot as plt
from layout_tools import add_panel_labels

fig = plt.figure(figsize=(7, 4), layout="constrained")
grid = fig.add_gridspec(2, 2, width_ratios=[1.5, 1])
main = fig.add_subplot(grid[:, 0])
top = fig.add_subplot(grid[0, 1])
bottom = fig.add_subplot(grid[1, 1], sharex=top)
add_panel_labels(fig, axes=[main, top, bottom], style="paren")
```

## 特殊坐标与数值

- **极坐标。** 雷达图可用 `projection="polar"` 和 `ax.set_theta_zero_location("N")`。先统一各指标的优劣方向，逐轴标明缩放。闭合时把第一项追加到末尾。
- **对数与偏差。** 含非正值的量不适合普通对数轴。对带符号偏差可标 `ax.axhline(0)`，差异跨数量级时考虑 `symlog` 并说明近零的线性范围。
- **精确读数。** 柱上标注可用 `ax.bar_label(bars, fmt="%.2f", padding=2)`。小数值可用 `ax.ticklabel_format(axis="y", style="sci", scilimits=(0, 0))`，复查指数标记是否与面板编号冲突。
- **事件定位。** 模型切换或早停可用 `ax.axvline(step, ls="--")`，按真实步数标记。文字使用 `xytext=(4, 6), textcoords="offset points"` 可与数据点保持固定显示距离。
