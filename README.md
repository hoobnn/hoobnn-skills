<div align="center">

# hoobnn-skills

Claude Code、Codex 通用的 Agent Skills，涵盖 Git 工作流、数据竞赛与数学建模。

[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)

**简体中文** · [English](README.en.md)

</div>

**hoobnn-skills** 是一组免费开源（MIT）的 Agent Skills，也是 Claude Code 插件市场：适用于 Claude Code、Codex、opencode、Grok Build 和 Antigravity CLI，包含 Git 提交与 worktree 工作流、数据竞赛（Kaggle / 天池）流程和数学建模（国赛 / 美赛）流程。遵循 [Agent Skills](https://agentskills.io) 规范，通过 `npx skills add` 安装。

目前包含三组：

- Git 工作流：生成 Conventional Commits 提交信息、管理 git worktree、回滚，以及给项目配好 gitmoji + commitlint + husky。
- 数据竞赛（Kaggle、天池、DataFountain 等）：开赛时的仓库初始化、实验记录、提交额度管理、复盘答辩、多题并行时的总控。
- 数学建模竞赛（国赛 CUMCM、美赛 MCM / ICM）支持选模、求解、出图和论文写作，既能做整题，也能单独处理已有成果。

## 安装

### 用 npx skills 安装

```bash
# 把全部 skill 装到 Claude Code（全局）
npx skills add hoobnn/hoobnn-skills --skill '*' -g -a claude-code -y

# 只装一个 skill 到 Codex
npx skills add hoobnn/hoobnn-skills --skill git-worktree -g -a codex -y
```

安装后需新开会话。用自然语言描述需求时，agent 会自动选择对应的 skill；也可以通过斜杠命令手动调用，例如 `/git-commit`、`/git-worktree add feature-ui`。

### 用插件市场安装

如需让 skill 随插件自动更新，可以通过插件市场安装。同一个 agent 不要同时使用两种安装方式，否则同名 skill 会重复出现。

Claude Code（装好后入口是 `/git-kit:git-commit`）：

```text
/plugin marketplace add hoobnn/hoobnn-skills
/plugin install git-kit@hoobnn-skills
```

Codex：

```bash
codex plugin marketplace add hoobnn/hoobnn-skills
codex plugin add git-kit@hoobnn-skills
```

Grok：

```bash
grok plugin marketplace add hoobnn/hoobnn-skills
grok plugin install git-kit@hoobnn-skills
```

可选的插件有 `git-kit`、`comp-kit`、`math-modeling`。

### 更新

```bash
npx skills update -g -y
```

用插件市场安装的 skill 随插件更新。

## Skill 列表

### Git 工作流（git-kit）

| Skill | 用途 | 示例 |
|---|---|---|
| `git-commit` | 分析 Git 改动，按项目规范拟写提交信息、建议拆分或提交。无配置时默认带 emoji | `/git-commit --all` |
| `git-worktree` | 在 `~/worktrees/<host>/<owner>/<repo>/` 下集中创建、列出、删除 worktree，可以把未提交的改动一起带过去 | `/git-worktree add feature-ui` |
| `git-rollback` | 默认用本地引用只读预览，确认执行后先备份，再按情况 reset 或 revert | `/git-rollback --branch dev` |
| `gitmoji-commitlint-setup` | 配置或排查 commitlint 和 Husky，支持 gitmoji 或纯 Conventional Commits，可用正反例验证实际钩子 | 「给这个项目配上 gitmoji 提交规范」 |

### 数据竞赛（comp-kit）

这组 skill 总结自两次参赛经验：一次时间序列决策赛，一次七道题并行的 CV / 语音赛。

| Skill | 用途 |
|---|---|
| `comp-init` | 按需建仓、整理规则、审计数据和验证本地基线。初始化不默认投递 |
| `comp-experiment` | 设计可比较的实验，诊断泄漏与分数偏差，记录结果和适用条件 |
| `comp-submit` | 校验提交物，安排单题额度，登记回执，区分上传、受理和评分，准备冻结包 |
| `comp-retrospective` | 从实验与回执提炼阶段结论、线上兑现率和后续计划，准备答辩材料 |
| `comp-campaign` | 多题进度看板、提交授权与额度分配、共享机器调度和远程训练值守 |

### 数学建模（math-modeling）

| Skill | 用途 |
|---|---|
| `math-modeling` | 按需选用建模、编程和论文工具。含 7 类算法资料、输入复验、图表检查、Word 与 LaTeX 校验、Excel、PDF 和论文检索 |

## 支持的 Agent

| Agent | 安装参数 `-a` | 手动调用 |
|---|---|---|
| Claude Code | `claude-code` | `/git-commit` |
| Codex | `codex` | `$git-commit` |
| opencode | `opencode` | `/git-commit` |
| Grok Build | `grok` | `/git-commit` |
| Antigravity CLI（agy） | `antigravity-cli` | `/git-commit` |

`-a '*'` 会装到 `npx skills` 支持的所有 agent。全局安装时文件放在 `~/.agents/skills`，Claude Code 和 Grok 通过软链读同一份。pi 和 MiniMax Code（mcode）会直接扫描 `~/.agents/skills`，不需要单独的 `-a`。

agy 全局安装时不读 `~/.agents/skills`，要在 `~/.gemini/config/skills.json` 里登记一次（写绝对路径，`~` 不会展开）：

```json
{ "entries": [ { "path": "/Users/<you>/.agents/skills" } ] }
```

## 常见问题

**支持哪些 agent？** Claude Code、Codex、opencode、Grok Build 和 Antigravity CLI（agy）；pi 和 MiniMax Code 直接扫描 `~/.agents/skills`。见上面的「支持的 Agent」。

**怎么安装、更新和卸载？** 推荐 `npx skills add hoobnn/hoobnn-skills --skill '*' -g -a claude-code -y` 安装，`npx skills update -g -y` 更新，卸载用 `npx skills remove -g`（也可以直接删 `~/.agents/skills` 下对应目录）。同一个 agent 不要同时用 `npx skills` 和插件市场两种方式装，否则同名 skill 会重复。

**只想要其中一个 skill 行吗？** 行，`--skill git-worktree` 这样按名字装；插件市场则是 `git-kit`、`comp-kit`、`math-modeling` 三个插件按组装。

**装好后怎么用？** 新开会话，直接用自然语言描述需求，agent 会选对应的 skill；也可以手动调用，Claude Code / opencode / Grok / agy 用 `/git-commit`，Codex 用 `$git-commit`。

**会联网或上传我的代码吗？** skill 本身是给 agent 读的说明文件和少量辅助脚本，不会收集或上传数据。会联网的只有明确调用外部服务的部分：`math-modeling` 的论文检索工具会访问 OpenAlex 和 AnySearch。

**skill 没有触发或装不上怎么办？** 先确认安装后新开了会话；`SKILL.md` 的 frontmatter 里 `name` 要和目录名一致，值以 `[` 或 `<` 开头时要加引号，否则 `npx skills` 会跳过；同一个 agent 重复装了两种方式也会冲突。

**和别的 skill 集合有什么不同？** 这里只收作者自己在 Git 工作流、数据竞赛和数学建模中反复使用的流程，保持精简；想找更大的通用 skill 合集，可以去 [Agent Skills](https://agentskills.io) 生态里挑。

## 编写 skill 的约定

- 入口写清适用场景、关键判断和操作边界。按需链接专业资料，确定性约束优先用脚本检查。经验值可作为建议，只有明确要求才作为硬限制。
- 改动脚本时用真实产物或最小样例验证，改动描述时检查相邻任务是否误触发。见[验证说明](evals/README.md)。

- skill 放在 `plugins/<plugin>/skills/<name>/SKILL.md`。frontmatter 里的 `name` 用小写加连字符，和目录名一致；值以 `[` 或 `<` 开头时要加引号，不然 `npx skills` 会跳过这个 skill。
- skill 目录里不要再放第二个 `SKILL.md`，子文档换个名字（比如 `GUIDE.md`），否则 Codex 和 opencode 会把它当成另一个 skill 注册。
- 需要斜杠命令的功能也写成 skill，不写 `commands/`。

## 许可证

[MIT](LICENSE) © 2026 hoobnn。可自由使用、修改和分发，需保留版权声明。以下内容除外：

- `plugins/math-modeling/skills/math-modeling/tools/docx`、`tools/pdf`、`tools/xlsx` 里有 Anthropic 官方 skill 的代码，许可见各目录下的 `LICENSE.txt`。
- math-modeling 改自 [XiaoMaColtAI/math-modeling-skill](https://github.com/XiaoMaColtAI/math-modeling-skill)（MIT License）。
