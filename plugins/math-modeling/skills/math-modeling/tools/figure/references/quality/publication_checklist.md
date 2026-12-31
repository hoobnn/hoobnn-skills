# 投稿图核对

以用户与目标期刊当届要求确定尺寸、格式和质量阈值。[期刊规格](journal_specs.md) 可作规划参考。

- **显示与打印**。按论文中的实际尺寸检查标签、单位、图例和面板是否清楚。要灰度印刷时用线型、符号辅助区分颜色。异常处理见 [视觉复核](visual_review.md)。
- **证据**。数字能回查到结果表。涉及样本或模型比较时说明独立样本的定义、分组、数据划分、种子或折数，必要时注明误差类型、检验和校正。常见误读见 [图型与统计陷阱](../design/viz_pitfalls.md)。
- **格式**。线条和文字适合矢量输出。确认 PDF 字体可用、SVG 文字可否编辑、位图按印刷尺寸有足够像素。尺寸和 DPI 取自实际要求。

工具路径相对 `tools/figure/`。例如单栏 PNG 要求 3.5 × 2.625 英寸，最低 300 DPI 时用

```bash
python scripts/check_figure.py "<PROJECT_ROOT>/figures/trend.png" \
  --width-in 3.5 --height-in 2.625 --min-dpi 300 --strict
```

`scripts/validate_figure.py <绘图脚本>` 可预查 Python 语法和常见风格风险，静态检查无法确认最终画面。
