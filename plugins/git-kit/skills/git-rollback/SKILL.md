---
name: git-rollback
description: 预览或执行 Git 分支回滚到 commit、tag 或历史状态，包括撤销最近提交、找回 reset 前的版本。仅丢弃未提交改动用 git restore。
allowed-tools: Read(**), Bash(git status:*), Bash(git branch -a:*), Bash(git tag --merged:*), Bash(git log:*), Bash(git reflog:*), Bash(git rev-list:*), Bash(git diff --stat:*)
argument-hint: '[--branch <branch>] [--target <rev>] [--mode reset|revert] [--depth <n>] [--dry-run] [--yes]'
---

# Git Rollback

## 只读预览（默认）

用本地引用确定 `--branch` 和 `--target`，必要时列最近 `--depth` 条提交（默认 20）。按时间恢复或找回误 reset 时查分支 reflog。
仅有远程跟踪引用时直接预览该引用，预览期间不 fetch、不切分支、不创建备份。

运行 `bash "<skill目录>/scripts/preview.sh" "<分支引用>" "<目标版本>"`，说明将撤销的提交、差异及拟执行的命令。
共享历史优先 `revert`，`reset` 会改写历史。显式 `--dry-run` 到此结束。

## 执行

- 仅在用户确认分支、目标和模式或指定 `--yes` 后执行。main、master、production 等受保护分支的 reset 需额外确认。
- 核实工作区干净、没有进行中的 Git 操作，必要时检查 LFS 和子模块。未提交改动先由用户决定如何保留。切到目标分支，复核分支和目标仍为预览的提交，创建 `backup/<branch>-<YYYYMMDD-HHMMSS>` 指向原分支头。失败即停。
- 用预览确定的目标 SHA 执行 `git reset --hard <sha>` 或 `git revert --no-edit <sha>..HEAD`。后者适用于线性祖先范围。含合并或目标不在祖先链上时，需整体恢复到目标树可用 `git read-tree -u -m HEAD <sha>` 后创建一次反向提交。遇到冲突停下报告。
- 核对 HEAD 文件树与目标一致，报告备份和结果。不自动推送，改写远端历史时由用户决定是否使用 `--force-with-lease`。
