# 视觉复核

优先查看实际导出物。矢量图可在最终尺寸渲染预览。使用 Matplotlib 时也可先定位缺字、裁切或刻度重叠，脚本位于 `tools/figure/scripts/`。

```python
from visual_qa import audit_layout, print_report, render_preview

print_report(audit_layout(fig))
render_preview(fig, "figures/_qa/preview.png", dpi=150)
```

| 读图发现 | 可选修正 |
|---|---|
| 中文、负号或希腊字母缺字 | `setup_style(lang='zh')`，核对实际字体是否包含目标字符 |
| 长标签裁切、刻度相交 | 调整留白和刻度密度，固定尺寸时避免导出裁边改变画布 |
| 误差棒、数据点被裁掉 | 复核轴范围和数据单位，适当增加边距 |
| 图例压住数据、标注重叠 | 直接标注或共享图例，调整 `xytext` 偏移 |
| 子图标签错位 | 检查 `layout_tools.add_panel_labels` 和布局约束 |
| 灰度下曲线无法区分 | 添加线型或标记，保持同一变量跨图语义一致 |

版面检测的警告需要结合成图判断。调整源代码后重新查看受影响的输出。
