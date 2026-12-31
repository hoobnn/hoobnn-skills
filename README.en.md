<div align="center">

# hoobnn-skills

Agent Skills for Claude Code and Codex, covering Git workflows, data science competitions and mathematical modeling.

[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)

[简体中文](README.md) · **English**

</div>

**hoobnn-skills** is a free, open-source (MIT) set of Agent Skills and a Claude Code plugin marketplace. It works with Claude Code, Codex, opencode, Grok Build and Antigravity CLI, and covers Git commit and worktree workflows, data science competition (Kaggle, Tianchi) workflows and math modeling contest (CUMCM, MCM / ICM) workflows. The skills follow the [Agent Skills](https://agentskills.io) spec and install with `npx skills add`.

There are three groups:

- Git workflow: write Conventional Commits messages, manage git worktrees, roll back, and set up gitmoji + commitlint + husky in a project.
- Data science competitions (Kaggle, Tianchi, DataFountain and similar): repo setup at the start, experiment records, submission quota, retrospectives and defense prep, and coordinating several tasks at once.
- Math modeling contests (CUMCM, MCM / ICM). Select a model, solve a problem, plot results or write a paper, independently or together.

Skill descriptions and prompts are written in Chinese.

## Install

### With npx skills

```bash
# Install every skill into Claude Code (global)
npx skills add hoobnn/hoobnn-skills --skill '*' -g -a claude-code -y

# Install a single skill into Codex
npx skills add hoobnn/hoobnn-skills --skill git-worktree -g -a codex -y
```

Start a new session afterwards. Describe what you want in plain words and the agent picks the matching skill, or call one directly with a slash command such as `/git-commit` or `/git-worktree add feature-ui`.

### From the plugin marketplace

Install through the plugin marketplace if you want skills to update with the plugin. Don't install the same agent both ways, or every skill shows up twice.

Claude Code (entry point becomes `/git-kit:git-commit`):

```text
/plugin marketplace add hoobnn/hoobnn-skills
/plugin install git-kit@hoobnn-skills
```

Codex:

```bash
codex plugin marketplace add hoobnn/hoobnn-skills
codex plugin add git-kit@hoobnn-skills
```

Grok:

```bash
grok plugin marketplace add hoobnn/hoobnn-skills
grok plugin install git-kit@hoobnn-skills
```

Available plugins: `git-kit`, `comp-kit`, `math-modeling`.

### Update

```bash
npx skills update -g -y
```

Skills installed from the plugin marketplace update with the plugin.

## Skills

### Git workflow (git-kit)

| Skill | What it does | Example |
|---|---|---|
| `git-commit` | Reviews changes, drafts messages, suggests splits or commits with project conventions. Defaults to emoji without a config | `/git-commit --all` |
| `git-worktree` | Creates, lists and removes worktrees under a central `~/worktrees/<host>/<owner>/<repo>/`, optionally carrying over uncommitted changes | `/git-worktree add feature-ui` |
| `git-rollback` | Previews local history without changing the repo. After confirmation, creates a backup and runs reset or revert | `/git-rollback --branch dev` |
| `gitmoji-commitlint-setup` | Installs or diagnoses commitlint and Husky with gitmoji or plain Conventional Commits. Tests the hook with valid and invalid messages | "set up gitmoji commit rules for this project" |

### Data science competitions (comp-kit)

These are distilled from two competitions: a time-series decision task, and a CV / speech event with seven tasks running in parallel.

| Skill | What it does |
|---|---|
| `comp-init` | Sets up a competition repo, archives rules, audits data and validates local baselines. Online submissions require authorization |
| `comp-experiment` | Designs comparable experiments, diagnoses leakage and score discrepancies, and records findings and limits |
| `comp-submit` | Checks artifacts, plans a single task’s quota, tracks uploads, acceptance and scores, and prepares frozen packages |
| `comp-retrospective` | Uses experiments and receipts to assess which gains transferred to the leaderboard, plan next steps and prepare a defense |
| `comp-campaign` | Coordinates progress, submission authority, quotas, shared compute and remote training across tasks |

### Math modeling (math-modeling)

| Skill | What it does |
|---|---|
| `math-modeling` | Supports modeling, implementation and writing independently. Includes notes on seven algorithm families, input and figure checks, Word and LaTeX validation, Excel, PDF and paper search |

## Supported agents

| Agent | `-a` value | Manual call |
|---|---|---|
| Claude Code | `claude-code` | `/git-commit` |
| Codex | `codex` | `$git-commit` |
| opencode | `opencode` | `/git-commit` |
| Grok Build | `grok` | `/git-commit` |
| Antigravity CLI (agy) | `antigravity-cli` | `/git-commit` |

`-a '*'` installs into every agent `npx skills` supports. A global install keeps the files in `~/.agents/skills`; Claude Code and Grok read the same copy through symlinks. pi and MiniMax Code (mcode) scan `~/.agents/skills` directly and need no `-a` of their own.

agy doesn't read `~/.agents/skills` globally. Register it once in `~/.gemini/config/skills.json` (use an absolute path; `~` is not expanded):

```json
{ "entries": [ { "path": "/Users/<you>/.agents/skills" } ] }
```

## FAQ

**Which agents are supported?** Claude Code, Codex, opencode, Grok Build and Antigravity CLI (agy); pi and MiniMax Code scan `~/.agents/skills` directly. See Supported agents above.

**How do I install, update and uninstall?** Install with `npx skills add hoobnn/hoobnn-skills --skill '*' -g -a claude-code -y`, update with `npx skills update -g -y`, and uninstall with `npx skills remove -g` (or delete the skill's folder under `~/.agents/skills`). Don't install through both `npx skills` and the plugin marketplace for the same agent, or the skills show up twice.

**Can I install just one skill?** Yes, by name, such as `--skill git-worktree`. Through the plugin marketplace the unit is a plugin: `git-kit`, `comp-kit` or `math-modeling`.

**How do I use them once installed?** Start a new session and describe what you need; the agent picks the matching skill. You can also call one by hand: `/git-commit` in Claude Code, opencode, Grok and agy, `$git-commit` in Codex.

**Do they use the network or upload my code?** A skill is a set of instructions for the agent plus a few helper scripts; none of it collects or uploads data. Only the parts that call outside services use the network: `math-modeling`'s paper search tool queries OpenAlex and AnySearch.

**A skill doesn't trigger or won't install?** Check that you started a new session after installing; that `name` in `SKILL.md` frontmatter matches the folder name, and is quoted if the value starts with `[` or `<` (otherwise `npx skills` skips it); and that you didn't install through both methods.

**How is this different from other skill collections?** It only holds the workflows the author uses repeatedly for Git, data science competitions and math modeling, kept short. For broader general-purpose collections, look through the [Agent Skills](https://agentskills.io) ecosystem.

## Conventions for writing skills

- Keep the entry point focused on when to use the skill, key decisions and operational boundaries. Link to specialist material as needed. Automate objective checks and treat rules of thumb as guidance.
- Check script changes against actual files or small fixtures. Test routing against similar tasks after changing descriptions. See the [evaluation guide](evals/README.md).

- Skills live at `plugins/<plugin>/skills/<name>/SKILL.md`. The frontmatter `name` is lowercase with hyphens and matches the folder name; quote values that start with `[` or `<`, or `npx skills` skips the skill.
- Don't put a second `SKILL.md` inside a skill folder. Name sub-documents something else (e.g. `GUIDE.md`), or Codex and opencode register them as separate skills.
- Anything that needs a slash command is written as a skill, not under `commands/`.

## License

[MIT](LICENSE) © 2026 hoobnn. Free to use, modify and distribute, provided the copyright notice is kept. Exceptions:

- `plugins/math-modeling/skills/math-modeling/tools/docx`, `tools/pdf` and `tools/xlsx` contain code from Anthropic's official skills; see `LICENSE.txt` in each folder.
- math-modeling is adapted from [XiaoMaColtAI/math-modeling-skill](https://github.com/XiaoMaColtAI/math-modeling-skill) (MIT License).
