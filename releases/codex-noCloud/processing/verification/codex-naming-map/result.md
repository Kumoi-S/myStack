# Codex agents and skills

Independent verification passed on 2026-12-13.

- Input `edb16d514b02533329ee305a092fe108be77cc92`
- Map `4136487ae236740ac8a74af8b97bb0f485dff586`
- Review `review_comments_20261213_173353/02`
- Result `babce6bc261dce8bd847a6fcb964c637826373df`

The [writing review](../../codex-naming-map/review_comments_20261213_173353/02-写法.md) and [completeness review](../../codex-naming-map/review_comments_20261213_173353/02-完备性.md) cover the same [46 mappings](../../codex-naming-map/review_comments_20261213_173353/02-送检稿.md). The [decision](../../codex-naming-map/review_comments_20261213_173353/02-裁定.md) closes eight items. Only the status differs in the [applied map](../../codex-naming-map/cursor-codex.md).

## File checks

The [output](../../../output/) contains 64 skills and two TOML agents. Of 586 files, 558 match the input exactly. The mapping changes 26 Markdown files and converts two agents to TOML. Both agents retain their names, descriptions and instructions. All five executable paths match the input. The reviewer checked all eight deletions, including the background fields. The review found no stale setup instructions or broken local references.

- Installation uses the same Codex home for the skills and agent definitions.
- [Setup](../../../output/skills/setup-pstack/SKILL.md) asks one question per turn. Only the optional import reads the old settings. [Dispatch](../../../output/skills/poteto-mode/SKILL.md#subagents) uses the global block and omits both model arguments for inherited choices.
- History readers filter by workspace and use thread IDs. Each workflow retains its scope. The category survey accepts multiple selections in chat.

The minimal-change and single-source checks passed. This review covered the files and tool signatures. It did not read private history.
