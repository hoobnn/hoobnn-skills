# Excel 附件与结果表

[read_excel_rows](scripts/read_rows.py) 读取缓存值，`sheet` 接受名称或从 0 起的序号。默认保留首行数据。仅在表头唯一时用 `header=True` 转为字典，重名列会被覆盖。`expected_rows` 核对去除表头和尾部空行后的行数。

openpyxl 不计算公式，缓存可能过期或为空。重算时用项目副本运行 `python scripts/recalc.py 结果.xlsx 60`，LibreOffice 会替换该文件。即使退出码为 0，也要查看 JSON 的 `status` 和 `error_summary`，核对关键单元格及模板公式、命名区域和验证规则。
