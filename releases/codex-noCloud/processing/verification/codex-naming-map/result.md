# Codex agents and skills

Independent verification passed on 2026-12-13.

- Input `3d1c9c04ef2b444e51b21afa04256f1d936fa77a`
- Map `66e9085d5e0b46df2721516b0d0e06a01109fc7d`
- Review `review_comments_20261213_012800/01`
- Result `44a4d02b5d5eafc228c500d7de80243f04ec6eb0`

## Scope

The [writing review](../../codex-naming-map/review_comments_20261213_012800/01-写法.md) and [completeness review](../../codex-naming-map/review_comments_20261213_012800/01-完备性.md) cover the same [48 rows and notes](../../codex-naming-map/review_comments_20261213_012800/01-送检稿.md). The [decision](../../codex-naming-map/review_comments_20261213_012800/01-裁定.md) identifies the [input tree](../../worktree-audit/). The verifier checked all 48 rows, including nine deletions, against the generated files. Only the status differs in the [applied map](../../codex-naming-map/cursor-codex.md).

The only changes since the [previous build](https://github.com/Kumoi-S/myStack/tree/633768f2fcebfc4e5535b497da72f290929508d2/releases/codex-noCloud/output) are 16 work paths in eight files. They now use `.agents/` at the project root.

## Output checks

- The [output](../../../output/) has 586 files. The changes cover 26 Markdown files and two agents converted to TOML. The remaining 558 files and all five executable paths match the input.
- Both [agent definitions](../../../output/agents/) parse as TOML. Each retains its name and description and supplies `developer_instructions` without a preset model.
- All 64 skills retain both explicit invocation settings. [Setup](../../../output/skills/setup-pstack/SKILL.md) starts with nine empty roles. [Dispatch](../../../output/skills/poteto-mode/SKILL.md#subagents) preserves the confirmed settings and checks inheritance before omitting either argument.
- The nine deletions leave no editing instructions at the affected calls. The history readers filter by workspace and page through turns and items. The category survey uses chat for multiple selections.
- The local Markdown links resolve. The eight upstream paths in [help](../../../output/skills/poteto-help/SKILL.md) exist in the pinned checkout. The packaged audit script passed the simulated worktree tests.

These checks cover the files and the audit fixtures. They did not install the package, save a user's model choices or read private conversations.
