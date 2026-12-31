---
name: LaTeX工具
description: 从模板创建、编译和校验数学建模 LaTeX 论文项目。
---

# LaTeX 论文

以下命令从 `PROJECT_ROOT` 执行，`<tool>` 指本目录的 `scripts/latex_paper.py`。按模板选择引擎和参考文献后端。用现有项目时跳过初始化。

```bash
python "<tool>" doctor --engine xelatex --bibliography-backend bibtex
python "<tool>" init 完整论文-LaTeX --contest cumcm --template 当届模板 --main main.tex
```

优先复制当届官方模板，保留文档类与配套资源，在副本中写作。可用 `--template-source`、`--template-version` 记录来源。没有官方模板时，`cumcm` 和 `mcm-icm` 可省略 `--template`、`--main` 使用内置基线，`generic` 需提供模板。入口以 `init` 返回的 `main_tex` 为准。

## 资源与构建

将论文用到的图表、代码和数据复制到 LaTeX 项目后，用 `bind` 绑定原件和副本。示例假设图表副本已在项目的 `figs/` 下。资源变更后同步两端并重新绑定。保留 `latex-project.json`。

```bash
python "<tool>" bind 完整论文-LaTeX/main.tex figures figs
python "<tool>" build 完整论文-LaTeX/main.tex --engine xelatex --publish 完整论文.pdf
python "<tool>" validate 完整论文-LaTeX/main.tex --contest cumcm --pdf 完整论文.pdf --quality-checks
```

构建在临时副本内执行，禁用 shell escape，图片使用 PDF、PNG 或 JPG。外部文献库需要 `latexmk`。编译失败、缺字、未解析引用或源码漂移会阻止发布。普通编译预警记录在 `warnings`，需要全部阻断时加 `--strict-warnings`。仅允许已核对的特定预警时，用 `--allow-warning <正则> --override-reason <理由>`，其余预警会阻断。

`--publish` 将 PDF 和同名 `.build.json` 写入 LaTeX 项目的直接父目录。默认保留旧版，明确需要替换时加 `--overwrite`。交付 PDF 前，校验对应的构建清单并抽看实际版面。

## 校验口径

`validate` 检查源码、引用、图表和资源绑定。`--quality-checks` 还要求 PDF，核对构建哈希并检查空白页、尺寸、字体与位图。仅检查源码时省略 `--pdf` 和 `--quality-checks`。根据报告修复 `issues`，对照实际模板判断 `warnings`。

仅按当届规则或用户明确要求传入以下限制。

- `--max-pages` 在 `cumcm` 下检查正文页数，按实际 PDF 指定 `--body-start-page`（多页时默认第 2 页）。有附录且无法自动定位时加 `--appendix-start-page`。其他竞赛检查总页数。
- `--min-pages` 检查 PDF 总页数。字词单位、公式、图、表和位图 DPI 下限分别用 `--min-content-units`、`--min-equations`、`--min-figures`、`--min-tables`、`--min-image-dpi`。
- `--questions q1 q3` 要求指定子问题有结果图，图标签分别以 `fig:q1-`、`fig:q3-` 开头。

需要转换为 Word 时，给 `doctor` 加 `--need-pandoc`，参见 [DOCX 工具](../docx/GUIDE.md)。
