# MATLAB 求解与出图

将编程手的 `scripts/` 加入 MATLAB 路径，按需调用 `check_matlab_env(["optimization"])`。核对求解器的 `exitflag` 和约束残差。

运行清单的版本取自 `version` 和 `ver`，例如从项目目录执行

```bash
python "<SCRIPTS>/repro_manifest.py" --project-root . --input data/input.csv \
  --seed 42 --runtime matlab --runtime-version "R2025b" \
  --dependencies '{"Optimization Toolbox":"25.2"}' --command 'matlab -batch "main(42)"'
```

绘图时可选 `apply_publication_style(fig, "zh", "report")`。需要 SVG 和 PNG 时，`export_publication_figure(fig, "figures/result_q1", 300)` 一并生成灰度预览，第四个参数设为 `false` 可省略预览。`audit_publication_figure(fig)` 报告标签裁切、标记密度等风险，第五个导出参数 `strictDesign=true` 时才阻止带警告的导出。只需要一种格式时可直接用 `exportgraphics`。
