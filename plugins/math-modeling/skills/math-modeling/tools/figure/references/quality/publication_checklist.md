# 投稿图核对

尺寸、字体、图号、格式与分辨率以本次投稿或赛题模板为准。下表是排版试算示例，不能据此判断是否合规。

| 版式举例 | 单栏宽（mm） | 双栏宽（mm） |
|---|---:|---:|
| [Nature](https://www.nature.com/nature/for-authors/formatting-guide) | 89 | 183 |
| Science | 55 | 183 |
| [IEEE](https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-graphics-for-your-article/) | 88.9 | 181.9 |
| [Elsevier](https://www.elsevier.com/authors/policies-and-guidelines/artwork-and-media-instructions) | 90 | 190 |
| PNAS | 87 | 178 |
| 中文双栏样例 | 80 | 170 |

- 位图最小宽度（像素）按 `宽度(mm) / 25.4 × 目标 DPI` 向上取整。在论文中放大图像会降低有效 DPI。固定尺寸导出时留意自动裁边。
- PDF 检查字体嵌入，SVG 若保留文字，其他机器可能替换字体。中文字体可在 `tools/figure/` 下用 `python scripts/setup_style.py --list-fonts` 查看。对排版后的页面做[视觉复核](visual_review.md)。
- 核对[统计口径与图注](../design/viz_pitfalls.md)。静态扫描 `python scripts/validate_figure.py <绘图脚本>` 仅提供源代码线索，不能确认导出件满足要求。

例如 PNG 要求 3.5 × 2.625 英寸、最低 300 DPI 时，在工具目录调用

```bash
python scripts/check_figure.py "<PROJECT_ROOT>/figures/trend.png" \
  --width-in 3.5 --height-in 2.625 --min-dpi 300 --strict
```
