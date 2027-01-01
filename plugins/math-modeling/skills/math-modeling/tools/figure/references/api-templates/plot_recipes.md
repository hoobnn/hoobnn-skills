# 建模绘图配方

片段以项目数据和已有 Matplotlib 坐标轴 `ax` 为输入。按需导入 `numpy as np`、`seaborn as sns`。样式、尺寸和交付格式随任务选择。

## 趋势、分布与关联

| 问题 | 画法 | 影响解读的细节 |
|---|---|---|
| 迭代或时间趋势 | `ax.plot(x, center)`，`ax.fill_between(x, lo, hi, alpha=.2, linewidth=0)` | 横坐标按实际顺序对齐，缺测处保留断点。注明阴影是跨次运行的波动、估计区间还是预测区间 |
| 各组原始观测 | `sns.boxplot(data=df, x="group", y="value", showfliers=False, ax=ax)` 叠加 `sns.stripplot(data=df, x="group", y="value", ax=ax)` | 这里关闭离群标记是因为已叠加所有点。稀疏样本可直接画点，配对观测可按对象连线 |
| 分布形态 | `ax.hist(values, bins="auto", density=True)`，可叠加 `sns.kdeplot(x=values, ax=ax)` | 分组比较时对齐分箱边界。峰形对带宽敏感，双峰也可能来自分组混合。小提琴图的 `cut=0` 只限制显示范围 |
| 变量关系 | `sns.scatterplot(data=df, x="x", y="y", hue="group", style="group", ax=ax)` | 分组趋势可能与总体相反。可对各组分别用 `sns.regplot(..., scatter=False, ci=None)` 叠加拟合线。密集散点可用 `ax.hexbin(x, y)` |
| 特征相关性 | `r = df[features].corr()`，`sns.heatmap(r, mask=np.triu(np.ones(r.shape, bool), 1), vmin=-1, vmax=1, center=0, cmap="RdBu_r", ax=ax)` | 成对缺失会使各格有效样本量不同。常量列相关系数未定义。用 `sns.pairplot(df[features])` 检查非线性关系 |

## 方法对比与组成

下面的 `table` 是行表示类别、列表示方法或组成部分的 DataFrame。分组柱比较同量纲的值，堆叠柱要求分量可相加。若展示占比，确认分母与缺失处理，零总量的占比未定义。

```python
def compare(ax, table, stacked=False):
    if table.empty or table.isna().any().any():
        raise ValueError("请检查空表或缺失的分量")
    table.plot.bar(ax=ax, stacked=stacked, rot=0)
    return ax
```

估计值与上下界在同一尺度上时，可用水平方向的区间图。上下界与点估计分开画，也能表达点估计落在区间之外的情形。

```python
def estimate_dot(ax, labels, values, lower, upper):
    y = np.arange(len(labels))
    ax.hlines(y, lower, upper, color="0.5")
    ax.plot(values, y, "o")
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    return ax
```

竖向误差棒 `ax.errorbar(x, y, yerr=[y - lo, hi - y], fmt="o")` 接收非负距离。区分独立重复、同一对象的多次测量和交叉验证折，别把相关观测当作独立样本计算标准误。标显著性时交代检验、校正及符号含义。

## 二分类评估

`y_true` 为同一评估集的 0/1 标签，`score` 越高越偏向正类。这个例子假定两类均存在且样本等权。抽样比例改变时，精确率和阳性率基线也会改变。

```python
from sklearn.metrics import precision_recall_curve

def pr_curve(ax, y_true, score, label):
    precision, recall, _ = precision_recall_curve(y_true, score)
    ax.step(recall, precision, where="post", label=label)
    ax.axhline(np.mean(y_true), linestyle="--", color="0.5", label="阳性率")
    ax.set(xlabel="召回率", ylabel="精确率")
    ax.legend()
    return ax
```

混淆矩阵按真实类别逐行归一化。下例用色深表示计数，另标行内比例。没有真实样本的行用破折号表示比例未定义。

```python
def confusion_2x2(ax, counts, labels=("阴性", "阳性")):
    m = np.asarray(counts)
    if m.shape != (2, 2) or not np.isfinite(m).all() or (m < 0).any():
        raise ValueError("需要 2×2 非负有限计数")
    image = ax.imshow(m, cmap="Blues", vmin=0)
    for (i, j), n in np.ndenumerate(m):
        total = m[i].sum()
        share = f"{n / total:.1%}" if total else "—"
        rgb = image.cmap(image.norm(n))[:3]
        color = "white" if np.dot(rgb, [.299, .587, .114]) < .5 else "black"
        ax.text(j, i, f"{n}\n{share}", ha="center", va="center", color=color)
    ax.set_xticks([0, 1], labels)
    ax.set_yticks([0, 1], labels)
    ax.set(xlabel="预测类别", ylabel="真实类别")
    return ax
```

## 多面板与交互

- 比较相同量纲时，可用 `plt.subplots(..., sharey=True, layout="constrained")` 共享尺度，保持同一变量跨面板的颜色或符号一致。
- Plotly 可用 `px.scatter(df, x="x", y="y", color="group", symbol="group")`，用 `fig.write_html(path)` 保留悬停信息。HTML 会嵌入绘图数据，交付时核对字段范围。静态导出可用配有 Kaleido 的 `fig.write_image(path)`。
- 含零或负值的数据无法完整显示在普通对数轴上。可选线性轴，或按实际量纲指定 `ax.set_xscale("symlog", linthresh=...)` 的近零线性范围。
