# 科研绘图

让图中的数值能回查到项目数据或求解结果。按问题选择图型和工具，按实际用途确定尺寸与格式。图注交代影响解释的筛选、单位、独立样本量和区间含义。按最终尺寸读图，核对文字、遮挡和结论。

以下路径相对本工具目录，产物写入项目。

| 需要时查阅 | 入口 |
|---|---|
| 数据分布、选图 | [场景速查](references/chart-types/chart_selection.md) · [统计与表达陷阱](references/design/viz_pitfalls.md) |
| 绘制 | [Python API 与示例](references/api-templates/api.md) · [配方](references/api-templates/plot_recipes.md) · [模板适配](references/api-templates/template_catalog.md) · [多面板布局](references/design/common_patterns.md) · [MATLAB](../../references/roles/编程手/references/MATLAB规范.md) |
| 检查单图 | `python scripts/check_figure.py <图路径> --strict`，位图按需加 `--min-dpi`、`--width-in`、`--height-in` · [缺字与排版](references/quality/visual_review.md) · [投稿](references/quality/publication_checklist.md) |
| 检查 SVG/PNG 集合 | `python "../../references/roles/编程手/scripts/figure_audit.py" <图目录> --strict`，按交付要求选择 `--require-pair`、`--min-dpi` 等，详见 `--help` |
