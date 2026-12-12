# Codex agents and skills

Independent verification passed on 2026-12-13.

- Input `0f3055ce0e1c8faeaff2bd15bbead812393341f6`
- Map `66e9085d5e0b46df2721516b0d0e06a01109fc7d`
- Review `review_comments_20261212_224100/01`
- Result `69a31ee3bc72289978d9eb9d70bd74b9e1e3bce7`

## Scope

The [writing review](../../codex-naming-map/review_comments_20261212_224100/01-写法.md) and [completeness review](../../codex-naming-map/review_comments_20261212_224100/01-完备性.md) cover the same [48 rows and notes](../../codex-naming-map/review_comments_20261212_224100/01-送检稿.md). The [decision](../../codex-naming-map/review_comments_20261212_224100/01-裁定.md) identifies the [input tree](../../worktree-audit/). The verifier checked all 48 rows, including nine deletions, against the generated files. Only the status differs in the [applied map](../../codex-naming-map/cursor-codex.md).

## Output checks

- The [output](../../../output/) has 586 files. The changes cover 26 Markdown files and two agents converted to TOML. The remaining 558 files and all five executable paths match the input.
- Both [agent definitions](../../../output/agents/) parse as TOML. Each retains its name and description and supplies `developer_instructions` without a preset model.
- All 64 skills retain both explicit invocation settings. [Setup](../../../output/skills/setup-pstack/SKILL.md) starts with nine empty roles. [Dispatch](../../../output/skills/poteto-mode/SKILL.md#subagents) preserves the confirmed settings and checks inheritance before omitting either argument.
- The nine deletions leave no editing instructions at the affected calls. The history readers filter by workspace and page through turns and items. The category survey uses chat for multiple selections.
- The local Markdown links resolve. The eight upstream paths in [help](../../../output/skills/poteto-help/SKILL.md) exist in the pinned checkout. The packaged audit script passed the simulated worktree tests.

These checks cover the files and the audit fixtures. They did not install the package, save a user's model choices or read private conversations.
