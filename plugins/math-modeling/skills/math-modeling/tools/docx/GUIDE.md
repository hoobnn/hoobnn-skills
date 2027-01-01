# Word 论文

脚本路径相对本工具目录。下例在项目目录执行，`$S` 指向此处的 `scripts` 目录。

## 编辑和转换

- [paper_format.py](scripts/paper_format.py) 的 `new_document(contest, template_path=...)` 默认清空示例正文，保留固定页时传 `preserve_template_content=True`。`equation(doc, latex)` 插入可编辑公式，`three_line_table(doc, rows)` 创建三线表，`save_document(doc, project_root, contest=...)` 校验论文结构后保存。
- 替换公式占位符用 `python "$S/equations.py" replace 原稿.docx --replace EQ_OBJECTIVE "x_i^2" --output 新稿.docx`，省略 `--output` 会覆盖原件。
- 整篇转换需 Pandoc。Markdown 将下例的 `convert-latex paper/main.tex` 换成 `generate 论文.md`。

```sh
python "$S/equations.py" convert-latex paper/main.tex --output 论文.docx --template 当届模板.docx
python "$S/equations.py" verify-conversion 论文.docx
```

转换默认拒绝覆盖或未核实的预警。仅在需要替换时加 `--overwrite`，已核对的预警用 `--allow-warning` 和 `--override-reason`。保留 `.conversion.json` 复验来源与输出，抽查转换后的公式、交叉引用和分页。

## 校验

- `python "$S/office/validate.py" 论文.docx` 检查 OOXML。
- `python "$S/paper_format.py" validate 论文.docx --contest cumcm` 检查完整论文的结构、占位符、图表编号及数字引文。错误列在 `issues`，另有 `warnings` 和 `metrics`。要求文献章节时可加 `--require-references`。按实际规则设数量限制，页数上下限需配合 `--rendered-pages` 填入同一统计范围的实测页数。

其他工具包括环境检测 `check_env.py`、解包和打包 `office/unpack.py` 与 `office/pack.py`、批注 `comment.py`、接受修订 `accept_changes.py`。
