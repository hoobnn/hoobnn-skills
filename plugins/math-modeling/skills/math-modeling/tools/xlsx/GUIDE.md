# Excel 附件与结果表

题目附件保持只读。使用现有模板时另存副本，保留工作表、公式、命名区域和验证规则。

## 读取

先确定工作表与表头。首行就是数据时，pandas 用 `header=None`。也可用 [read_rows.py](scripts/read_rows.py) 读取缓存值。已知行数时用 `expected_rows` 校验，表头不计入数据行数。

```python
from scripts.read_rows import read_excel_rows

rows = read_excel_rows("data/input.xlsx", sheet=0, header=False)
```

## 公式

openpyxl 不计算公式。若需要更新结果，在项目副本上运行 `python scripts/recalc.py "<PROJECT_ROOT>/results/结果.xlsx" 60`，需要 LibreOffice。重算会替换指定文件。核对 JSON 的 `status`、`error_summary` 及关键单元格与求解结果是否一致。
