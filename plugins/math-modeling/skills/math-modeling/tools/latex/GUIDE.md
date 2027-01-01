# LaTeX 论文

在项目根目录使用 [latex_paper.py](scripts/latex_paper.py)，下例以 `$T` 指代脚本路径。已有论文沿用原入口。新建可用 `python "$T" init paper --contest cumcm --template 当届模板 --main main.tex`，按返回的 `main_tex` 调整路径。无模板时 `cumcm`、`mcm-icm` 有内置起稿模板。

```sh
python "$T" bind paper/main.tex figures figs
python "$T" build paper/main.tex --engine xelatex --publish 论文.pdf
python "$T" validate paper/main.tex --contest cumcm --pdf 论文.pdf --quality-checks
```

- **资源**　`bind` 适用于带 `latex-project.json` 的项目。示例要求 `figures/` 与已有副本 `paper/figs/` 一致。原件更新后同步副本并重新绑定。
- **编译**　`doctor` 可查引擎依赖。外部文献库需 latexmk，编译禁用 shell escape，SVG/EPS 先转 PDF 或位图。`--publish` 将 PDF 与同名 `.build.json` 写入论文目录的直接父目录，替换旧版需 `--overwrite`。缺字、引用未解析或源码漂移会阻止发布。普通预警用 `--strict-warnings` 才全部阻断，`--allow-warning` 配合 `--override-reason` 仅放行已核对的匹配项。
- **校验**　只查源码时省略 `--pdf` 和 `--quality-checks`。后者核对构建与实际 PDF，页数、图表数和 DPI 限制按需传入，详见 `validate --help`。`--max-pages` 对 `cumcm` 仅计正文，核对 `--body-start-page` 和 `--appendix-start-page`。其他赛制及 `--min-pages` 计总页数。`--questions q1` 专用于要求带 `fig:q1-` 前缀的结果图。

转 Word 见 [DOCX](../docx/GUIDE.md)。
