---
name: git-worktree
description: 创建、列出、清理 Git worktree，包括开独立分支目录并行开发、迁移未提交改动或 stash。
allowed-tools: Read(**), Bash(git worktree:*), Bash(git branch:*), Bash(git remote:*), Bash(git config:*), Bash(git checkout:*), Bash(git rev-parse:*), Bash(git stash:*), Bash(cp:*), Bash(pwd)
argument-hint: '<add|list|remove|prune|migrate> [path] [-b <branch>] [--track] [--guess-remote] [--detach] [--no-checkout] [--lock] [--from <source-path>] [--stash]'
---

# Git Worktree

## 创建

在仓库中运行 `bash "<skill目录>/scripts/path.sh" "<path>"` 获取空闲路径。默认布局为
`~/worktrees/<host>/<owner>/<repo>/<名称>`，本地仓库用 `local/<主仓库名>`，根目录可用 `git config worktree.root` 指定绝对路径。
名称里的 `/` 变成 `-`，分支名不变。

`add <path>` 默认从 main / master 新建同名分支，`-b` 可另指定分支。按需使用已有分支、跟踪远程或分离 HEAD，透传 `--no-checkout`、`--lock`。
尊重 Git 对已检出分支和已占用目录的保护。创建后从主仓库复制被忽略的 `.env` 和 `.env.*`，保留权限和时间，
跳过模板、符号链接及已有文件。报告路径、分支、复制的文件名，勿输出内容。

支持会话切换时进入新目录并核对分支。Claude Code 用 `EnterWorktree(path: "<绝对路径>")` 进入已注册的目录。

## 管理与迁移

- `list`、`remove`、`prune` 以 `git worktree list` 登记为准。删除前核实目标、在用状态与未提交或被忽略的文件。旧目录迁移见 [移动目录](references/move.md)。
- `migrate <target>` 从当前目录、`--from` 指定的 worktree 或 `--stash` 迁移改动。先核对源改动，确认目标干净，保留暂存、未暂存和未跟踪内容。用 `stash apply --index` 等方式恢复，验证前保留原始改动或 stash，冲突时保留恢复点。
