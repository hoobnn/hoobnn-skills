# 远程训练守夜与恢复

## 判断进度

进程存在只表示某个时刻在运行。自动重启可能反复拉起失败任务。比较两次巡检的步数、日志或预期产物增量，按正常产出间隔设置告警。退出后再核对退出码、目标产物和日志。

下面用远端 `pgrep` 区分任务仍在、未找到和检查失败。将 `HOST` 和匹配式换成实际主机与唯一任务标识。方括号可避免匹配查询命令本身。

```sh
if state=$(ssh -o BatchMode=yes -o ConnectTimeout=8 HOST '
  if pgrep -f "[t]rain[.]py --run-id run42([[:space:]]|$)" >/dev/null; then
    echo running
  elif [ "$?" -eq 1 ]; then
    echo absent
  else
    exit 2
  fi
'); then
  case "$state" in
    running|absent) echo "$state" ;;
    *) echo unknown ;;
  esac
else
  echo unknown
fi
```

连接失败或输出异常时保持未知，避免误启第二份任务。

## 后台环境

`launchd` 或 cron 的 PATH 可能缺少交互式 shell 中的工具。下面是 macOS 上使用 uv 的启动检查示例。

```sh
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"
command -v uv >/dev/null || { echo "uv not found" >&2; exit 1; }
```

日志为空时检查工作目录、启动命令的退出码和依赖。下载任务按内容指纹去重，重试前检查可用磁盘。

## 中断与恢复

- 机器重启或 WSL 关闭后，先确认现有任务、自动恢复策略和机器余量，再协调启动顺序。内存紧张时优先延后新任务，避免干扰其他人的训练。
- 按可接受的计算损失安排保存频率，记录运行标识、日志与断点路径。续训前检查代码、输入、参数与断点是否匹配，确认所需的优化器、训练轮次、随机状态等可恢复。保留异常现场，必要时用新目录重跑。
