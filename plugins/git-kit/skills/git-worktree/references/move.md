# 移动已有 worktree

遇到旧布局时，先确认用户要迁移且目录没有在用。用 `scripts/path.sh` 计算新路径，创建上级目录后运行
`git worktree move <旧路径> <新路径>`。含子模块时 Git 可能拒绝移动，需单独核实子模块路径和工作状态。
若目录已手动移走，可用 `git worktree repair <新路径>` 修复登记。

核对新位置的分支、改动与 `git worktree list`。按需重建含旧路径的虚拟环境，重新授权 direnv。
