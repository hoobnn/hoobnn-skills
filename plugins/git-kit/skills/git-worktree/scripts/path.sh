#!/usr/bin/env bash
# Print an unused worktree path without creating anything.
set -eu
fail() { echo "$1" >&2; exit 1; }
[[ $# == 1 && -n $1 ]] || fail 'usage: path.sh <name>'
root=$(git config --path --get worktree.root || printf '%s' "$HOME/worktrees")
[[ $root == /* || $root == [A-Za-z]:/* ]] || fail 'worktree.root 需要绝对路径'
trees=$(git -c core.quotePath=false worktree list --porcelain)
main=${trees%%$'\n'*}
main=${main#worktree }

url=$(git remote get-url origin 2>/dev/null || :)
case "$url" in
    file://*|[A-Za-z]:/*) url='' ;;
    *://*) url=${url#*://} ;;
    *:*) url=${url/:/\/} ;;
    *) url='' ;;
esac
if [[ -n $url ]]; then
    [[ $url == */* ]] || fail 'origin 缺少仓库路径'
    host=${url%%/*}
    host=${host##*@}
    repo=${url#*/}
    repo=${repo%%[?#]*}
    repo=${repo#/}
    repo=${repo%/}
    key="${host%%:*}/${repo%.git}"
else
    key="local/${main##*/}"
fi
relative="$key/${1//\//-}"
case "/$relative/" in
    *//*|*/./*|*/../*|*\\*|*$'\n'*) fail 'origin 或目录名称不合法' ;;
esac
path="${root%/}/$relative"
[[ $path != "$main"/* ]] || fail '目标不能位于主仓库内'
[[ ! -e $path && ! -L $path ]] || fail "目标路径已占用: $path"
if grep -Fxq "worktree $path" <<< "$trees"; then
    fail "路径仍登记在 Git 中: $path"
fi
printf '%s\n' "$path"
