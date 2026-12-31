---
name: DOCX工具
description: 用 Word 模板构建或转换建模论文，校验 DOCX、可编辑公式、图表和文献引用。
---

# Word 论文

以下路径相对本工具目录。输入与模板只读，输出写入 `PROJECT_ROOT`。按任务选用构建、转换或编辑工具。

## 构建和编辑

- 用 `scripts/paper_format.py` 的 `new_document(contest, template_path=...)` 继承当届模板。默认清除示例正文，需保留固定摘要页、编号页时传 `preserve_template_content=True`。无模板时可用 `cumcm` 或 `mcm-icm` 基线。
- `equation(doc, latex)` 生成可编辑 OMML，`three_line_table(doc, rows)` 插入三线表。`save_document(doc, project_root, contest=...)` 校验后原子保存完整论文。
- 已有 DOCX 可用 `python scripts/equations.py replace 输入.docx --replace EQ_OBJECTIVE "x_i^2" --output 输出.docx`。复杂公式可随整篇文稿交给 Pandoc。

## 从 LaTeX 或 Markdown 转换

需 Pandoc。LaTeX 转换从主文件目录解析图片、子文件和 BibTeX，Markdown 改用 `generate 论文.md`。

```sh
python scripts/equations.py convert-latex "<PROJECT_ROOT>/完整论文-LaTeX/main.tex" --output "<PROJECT_ROOT>/完整论文.docx" --template "<PROJECT_ROOT>/当届模板.docx"
python scripts/equations.py verify-conversion "<PROJECT_ROOT>/完整论文.docx"
```

转换生成的 `.conversion.json` 绑定源文件、资源、模板和输出，有变更后重新转换并核验。默认拒绝覆盖和存在 Pandoc 警告的转换，已确认需替换时用 `--overwrite`，已核实无影响的警告可用 `--allow-warning` 精确匹配并附 `--override-reason`。核对宏、交叉引用和文献格式。

## 验收

```sh
python scripts/office/validate.py "<PROJECT_ROOT>/完整论文.docx"
python scripts/paper_format.py validate "<PROJECT_ROOT>/完整论文.docx" --contest cumcm --rendered-pages N
```

第一条检查 OOXML。第二条用于完整论文，`issues` 中的结构缺失、占位符、图表编号和数字文献引用不一致等错误会返回非零退出码。复核 `warnings` 中的疑似残留，`metrics` 提供实测数量。若无数字引文也要求列出参考文献，加 `--require-references`。文献真实性和论证仍需对照来源。

仅按当届规则或用户明确要求传 `--min-content-units`、`--min-equations`、`--min-figures`、`--min-tables`、`--min-pages` 或 `--max-pages`。页数限制需配合 `--rendered-pages`，N 填渲染后按相同范围统计的页数（如仅正文）。只检查结构时可省略页数。最终排版按渲染效果检查分页、公式、图表和字体。

## 其他操作

- 环境排查用 `scripts/check_env.py`，工具自测用 `scripts/self_check.py`。
- `scripts/office/unpack.py` 和 `pack.py` 解包与重打包，`scripts/comment.py` 向解包目录添加批注及回复。
- `python scripts/accept_changes.py 输入.docx 已接受修订.docx` 用隔离的 LibreOffice 配置接受修订。
