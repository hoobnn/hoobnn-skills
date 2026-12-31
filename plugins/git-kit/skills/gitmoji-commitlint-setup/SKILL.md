---
name: gitmoji-commitlint-setup
description: 配置或排查 Git 提交信息校验，含 gitmoji 或纯 Conventional Commits、commitlint 与 Husky commit-msg 钩子。适用于统一提交风格、钩子不生效、monorepo 配置放置问题。日常生成提交信息用 git-commit。
---

# 提交信息校验

按请求处理配置、迁移或排障。只问放置位置或原因时保持只读。

## 配置

- 在 Git 仓库根目录（包括 monorepo）检查已有 commitlint 配置、`core.hooksPath`、钩子和 `prepare`。保留原有逻辑，有冲突先确认如何合并。
- 用项目工具链安装开发依赖 `@commitlint/cli` 和 `husky`。非 Node 项目可补最小 `package.json`。
- 按用户选择或项目惯例采用 [emoji 版](assets/commitlint.config.emoji.js) 或 [纯 Conventional 版](assets/commitlint.config.plain.js)，无偏好默认 emoji。新配置复制到根目录 `commitlint.config.cjs`，两份模板均为 CommonJS。
- 新装 Husky 时将 `husky` 接入 `prepare` 并运行本地 `husky` 初始化钩子路径。`.husky/commit-msg` 调用 `commitlint --edit "$1"`。避免用 `husky init` 覆盖现有脚本。

## 验证

在目标仓库根目录用项目的 Node 运行 [验证脚本](scripts/verify.mjs)，按所选模板传 `emoji` 或 `plain`。

```sh
node "<SKILL_ROOT>/scripts/verify.mjs" emoji --hook
```

`--hook` 额外通过 Git 用临时消息验证实际钩子，不创建提交。仅在钩子可安全重复执行时使用。否则只测配置并说明未验证的部分。自定义规范按实际规则调整用例。
