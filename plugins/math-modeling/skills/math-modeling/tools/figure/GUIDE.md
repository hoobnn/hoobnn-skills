# 科研可视化

用实际数据回答题目中的问题，按用户和目标模板选择图型、尺寸及交付格式。按需画分布、过程或结果图。样本筛选、聚合与误差区间应可追溯，标明影响解释的样本量、单位和统计口径。

## 绘制与核对

- 不熟悉的数据可用 `scripts/profile_data.py data.csv --group group` 初查[缺失、样本量和分布](references/guides/data_profiling.md)。
- Python 可从本目录的 `scripts/` 导入 `setup_style`、`visual_qa`、`export_figure`。按格式导出，例如 `export_figure(fig, "figures/trend", formats=["png"], dpi=300, tight=False)`。固定物理尺寸时避免裁边改变画布。MATLAB 见 [求解与出图](../../references/roles/编程手/references/MATLAB规范.md)。
- 导出后按最终显示尺寸读图。核对结论与数据，关注文字缺失、遮挡、坐标截断、图例与颜色辨识。问题在源代码修正后复查。

## 选用检查

路径相对本工具目录，图形产物写入项目。按任务选择脚本，单图无需整套目录审计。

| 需要验证 | 用法 |
|---|---|
| 单图的文件格式、分辨率或尺寸 | `python scripts/check_figure.py <图路径> --strict`。可指定 `--min-dpi`、`--width-in`、`--height-in` |
| SVG/PNG 集合、交付要求 | `python "../../references/roles/编程手/scripts/figure_audit.py" <图目录> --strict`。仅错误返回非零，检查顶层原图，同名多格式算一张 |
| 版面或字体异常 | `visual_qa.audit_layout(fig)` 和 [视觉复核](references/quality/visual_review.md) |

目录审计默认接受单一格式。明确要求时可传 `--require-pair` 检查 SVG 与 PNG 成对，`--min-dpi 300` 限定 PNG 分辨率，`--questions q1 q2` 按文件名中的下划线分段检查子问题。仅在确实要求分类时传 `--min-per-category N` 检查 `raw_`、`process_`、`result_`，与子问题合用时逐类核对 `result_q1_*` 等。文件名不能证明图意。

## 按需查阅

- [图型选择](references/chart-types/chart_selection.md) · [常见误导](references/design/viz_pitfalls.md) · [多面板布局](references/guides/figure_contract.md)
- [绘图配方](references/api-templates/plot_recipes.md) · [模板适配](references/guides/asset_adaptation.md) · [辅助函数](references/api-templates/api.md) · [端到端示例](references/guides/tutorials.md)
- [图注](references/guides/figure_legend_conventions.md) · [投稿核对](references/quality/publication_checklist.md) · [期刊规格参考](references/quality/journal_specs.md)
