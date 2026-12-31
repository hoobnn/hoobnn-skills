#!/usr/bin/env bash
# Inspect local commits without touching the index, fetching objects or switching branches.
set -eu
[[ $# == 2 ]] || { echo "usage: preview.sh <branch-ref> <target>" >&2; exit 2; }
export GIT_OPTIONAL_LOCKS=0 GIT_NO_LAZY_FETCH=1 GIT_PAGER=cat
from=$(git rev-parse --verify --end-of-options "$1^{commit}")
to=$(git rev-parse --verify --end-of-options "$2^{commit}")
printf 'from %s\nto   %s\n当前工作区\n' "$from" "$to"
git -c core.fsmonitor=false status --porcelain --branch
if ! git merge-base --is-ancestor "$to" "$from"; then
    echo '目标不是分支祖先，不能用范围 revert 恢复目标树。'
elif [[ -n $(git rev-list --max-count=1 --merges "$to..$from") ]]; then
    echo '范围包含合并提交，直接 revert 需要处理主线选择。'
fi
git -c log.showSignature=false log --oneline --no-decorate "$to..$from"
git diff --stat --no-ext-diff --no-textconv "$from" "$to"
