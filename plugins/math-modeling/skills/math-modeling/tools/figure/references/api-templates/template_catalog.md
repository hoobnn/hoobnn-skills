# 复用绘图模板

在项目目录中改副本，保留原文件、许可证和归属。确认字段含义、单位、独立样本及统计口径。只借用布局时，替换演示数据和示例误差条，核对筛选或聚合前后的记录数。

| 模板中的处理 | 对新数据核对 |
|---|---|
| 对数、开方、比率 | 正值域、非负域、零分母及非有限值 |
| 分箱、密度、拟合 | 有效样本量、不同观测值、带宽和分箱规则 |
| 相关、聚类、检验 | 缺失、重复单元、数据划分与多重比较 |
| 收敛轨迹 | 区分迭代步和计算预算，见[独立重复示例](api.md) |
| 分组柱、点估计、PR 和混淆矩阵 | 见[绘图配方](plot_recipes.md) |

## 已有 ROC 坐标

按阈值从高到低保留完整曲线。同一 FPR 上的多点可能构成竖直段，单独按 FPR 排序可能打乱路径。下面示例计算含两端点的完整梯形面积。部分曲线请另标积分范围。

```python
import numpy as np

def plot_roc(ax, fpr, tpr, label):
    x, y = np.asarray(fpr, float), np.asarray(tpr, float)
    if x.ndim != 1 or x.size < 2 or x.shape != y.shape:
        raise ValueError("需要成对的一维 ROC 坐标")
    for v in (x, y):
        if not np.isfinite(v).all() or v[0] != 0 or v[-1] != 1 or (np.diff(v) < 0).any():
            raise ValueError("核对阈值顺序、端点及有限性")
    auc = np.sum(np.diff(x) * (y[1:] + y[:-1]) / 2)
    ax.plot(x, y, label=f"{label} (AUC = {auc:.3f})")
    ax.set(xlabel="FPR", ylabel="TPR", xlim=(0, 1), ylim=(0, 1))
    ax.legend()
    return auc
```

## 参数灵敏度热力图

矩阵行对应参数，列对应指标。量纲不同时可分面或说明归一化基准。下面示例按同一尺度着色，使用实际色阶选取标注文字颜色，缺失值留空。

```python
import numpy as np

def sensitivity(ax, values, parameters, metrics):
    z = np.asarray(values, float)
    if z.shape != (len(parameters), len(metrics)) or not np.isfinite(z).any():
        raise ValueError("请核对标签、矩阵形状和有效值")
    if np.isinf(z).any():
        raise ValueError("请核对分母及无穷值")
    im = ax.imshow(np.ma.masked_invalid(z), cmap="viridis", aspect="auto")
    ax.figure.colorbar(im, ax=ax)
    ax.set_xticks(range(len(metrics)), metrics)
    ax.set_yticks(range(len(parameters)), parameters)
    for (i, j), value in np.ndenumerate(z):
        if np.isfinite(value):
            rgb = im.cmap(im.norm(value))[:3]
            color = "white" if np.dot(rgb, [.299, .587, .114]) < .5 else "black"
            ax.text(j, i, f"{value:.2f}", color=color, ha="center", va="center")
    return im
```
