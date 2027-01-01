# Skill 验证

## 行为回归

仓库根目录执行。使用已有 Git、Bash、Node 和仓库的开发依赖。Python 依赖通过 uv 临时提供。

```bash
PYTHONDONTWRITEBYTECODE=1 uv run --no-project --python 3.13 --with numpy --with pandas --with python-docx --with pillow python -m unittest discover -s evals/behavior -v
```

用 `-p 'test_git_*.py'` 等参数选组。运行前确认项目依赖可用，并留意输出中的 `skipped`。用例核对各 Skill 的本地链接和触发用例文件，并在临时目录检查实际 Git 状态、钩子、实验数据、候选与回执、文档及图形。LaTeX 发布测试使用模拟编译器，真实交付还需本机引擎和导出件检查。

涉及任务范围时，再用独立上下文试做。例如只对部分暂存的改动拟写标题、只根据赛题说明建仓、只交付一张图。检查实际改动和产物，留意是否多做了提交、训练或额外文件。

## 多个 Skill 同时可见时的路由

`trigger/` 覆盖 8 个 Skill，共 200 条查询。`comp-research` 有 30 条正例和 30 条近邻负例，其余各有 10 条正例和 10 条近邻负例。以下命令从工作区读取名称和描述，打乱查询并隐去标签。脚本本身不调用模型。

```bash
cd evals/runner
python3 -B -m scripts.routes > /tmp/skill-queries.txt
# 让独立评估者只看上面的文件，按首行说明将结果写入 /tmp/skill-routes.txt
python3 -B -m scripts.routes /tmp/skill-routes.txt
```

正例要求选中目标，负例只排除该目标，不能据此推断其他选择都正确。缺少预测、ID 重复或未知名称会报错。这项测试衡量描述的可区分性。选中 `comp-research` 后能否正确处理建仓、实验或复盘，需用独立任务验证。要测客户端是否真的调用 Skill，使用下面的单项测试。

## Claude Code 单项触发测试

```bash
cd evals/runner
env -u CLAUDECODE python3 -m scripts.run_eval \
  --eval-set ../trigger/<skill>.json \
  --skill-path ../../plugins/<plugin>/skills/<skill> \
  --runs-per-query 3 --num-workers 4 --timeout 150 --verbose
```

按上述参数，`comp-research` 约调用 180 次 `claude -p`，其他 Skill 各约 60 次。上例使用三次投票，应触发用例至少命中两次。确认账号和配额可用，限流、调用异常或超时可能被计为未触发，出现这些情况时该轮结果不可信。

每次运行使用独立的 `runs/<uuid>/`，仅生成待测命令，并在结束后清理。请在没有同名已安装 Skill 的隔离环境执行，避免测到安装版。Runner 等待最多四轮，允许模型先思考或查看项目。单项测试无法衡量多个 Skill 的竞争。

## 兼容性

- 三个 Git 命令保留 Claude Code 的 `argument-hint`。Codex 的 `quick_validate.py` 目前不接受该扩展字段。可在临时副本中只移除此字段再校验通用格式。
- 竞赛校验器需要配置实际 `MANIFEST`。候选准入需要实际提交包和已配置的指标，空回归不再通过。`comp-research/assets/` 实验脚本的 `noise`、`weak`、`real`、`gate_min_gain` 和 `noise_band` 不再预设判断值，接入旧项目时注意处理 `null`。显式阈值见[实验说明](../plugins/comp-kit/skills/comp-research/references/resolution-and-exposure.md)。
- 数学建模的篇幅、图表数量与分辨率按实际要求传参。工具用退出码或 `issues` 表示错误，普通建议和实测指标单列。绘图 CLI 用 `--strict` 将错误反映到退出码，LaTeX 构建可用 `--strict-warnings` 将普通预警也作为错误。
