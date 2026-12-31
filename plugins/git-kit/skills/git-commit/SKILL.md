---
name: git-commit
description: 分析 Git 改动、建议拆分、生成 Conventional Commits 信息，或按项目规范提交、修补上次提交。配置或排查提交校验用 gitmoji-commitlint-setup。
allowed-tools: Read(**), Bash(git status:*), Bash(git diff:*), Bash(git add:*), Bash(git restore --staged:*), Bash(git commit:*), Bash(git rev-parse:*), Bash(git config:*), Bash(git log:*)
argument-hint: '[--no-verify] [--all] [--amend] [--signoff] [--no-emoji] [--scope <scope>] [--type <type>]'
---

# Git 提交

仅用 Git 分析和提交，不改工作区文件。只要求写提交信息或建议时保持只读。

## 范围

- 结合状态和两份 diff 区分已暂存与未暂存内容。冲突、变基中或 detached HEAD 时先确认操作意图。
- 默认只提交已暂存内容。暂存区为空时，`--all` 表示执行 `git add -A`，否则给出分组建议，按用户指定的范围暂存。避免带入无关改动，尤其是部分暂存的文件。
- 能独立回退的改动可建议分拆，列出各组路径。

## 信息与提交

语言、署名和格式遵循项目约定与历史。读取实际生效的 commitlint 配置，带 `emoji-type-match` 时按其映射配对，纯 Conventional 配置省略 emoji。

无配置时默认用 `✨ feat(scope): subject` 形式，scope 可省略。默认映射如下，单独安装也可用。

`✨ feat` · `🐛 fix` · `📝 docs` · `🎨 style` · `♻️ refactor` · `⚡️ perf` · `✅ test` · `📦️ build` · `👷 ci` · `🔧 chore` · `⏪️ revert`

`--type`、`--scope`（默认转小写）覆盖推断，`--no-emoji` 省略前缀。破坏性变更标 `!` 或 `BREAKING CHANGE`。

用带引号的 heredoc 将信息传给 `git commit -F -`，兼容 worktree。按请求传递 `--amend`、`--signoff`。仅显式指定 `--no-verify` 时跳过钩子。
