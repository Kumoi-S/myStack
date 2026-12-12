# pstack for local Codex sessions

Build `agents/` and `skills/` for Codex Desktop. Run workers locally and use scheduled turns for long waits. This release excludes event wake and the webhook-only `make-bot-ui` skill.

Use the pinned [Cursor plugins](../../sources/cursor-plugins/) checkout and Cursor's [create-skill](../../sources/etc/create-skill/SKILL.md) from `~/.cursor/skills-cursor/create-skill/`. The target installation needs Codex CLI and the Visualize plugin for `$visualize`.

## Build

Paths in the table are relative to `processing/`. For each adaptation, copy the preceding result with its Git modes and edit the copy. An independent verifier applies the stage's `verification.md` before the next step. Stop on a missing input, a failed check or a pending human decision.

Save the verdict in `processing/verification/<stage>/result.md`. Record the source commit for extraction and the input tree ID for each adaptation. Record the output tree ID as `Result`.

| Step | Input | Result |
| --- | --- | --- |
| [Select pstack and four Team Kit skills](../../stages/pstack/extract/requirements.md) | Pinned checkout | `extract/` |
| [Set project work paths](../../stages/pstack/agent-conventions/requirements.md) | `extract/` | `agent-conventions/` |
| [Handle repositories without a Git remote](../../stages/pstack/local-pr-fallback/requirements.md) | `agent-conventions/` | `local-pr-fallback/` |
| [Schedule same-thread follow-ups](../../stages/pstack/codex-heartbeat/requirements.md) | `local-pr-fallback/` | `codex-heartbeat/` |
| [Bundle Cursor's authoring skill and adapt charts](../../stages/pstack/codex-skill-tools/requirements.md) | `codex-heartbeat/` and `sources/etc/create-skill/` at the repository root | `codex-skill-tools/` |
| [Require explicit calls](../../stages/pstack/codex-skill-invocation/requirements.md) | `codex-skill-tools/` | `codex-skill-invocation/` |
| [Run workers locally](../../stages/pstack/local-worker-fallback/requirements.md) | `codex-skill-invocation/` | `local-worker-fallback/` |
| [Require a model choice for each role](../../stages/pstack/role-models/requirements.md) | `local-worker-fallback/` | `role-models/` |
| [Check worktree activity before cleanup](../../stages/pstack/worktree-audit/requirements.md) | `role-models/` | `worktree-audit/` |
| [Map the remaining Codex calls](../../stages/pstack/codex-naming-map/requirements.md) | `worktree-audit/` and [upstream call definitions](../../sources/cursor-plugins/pstack/docs/harness/claude-code.md) | `codex-naming-map/tree/` after approval |

Keep the editable [mapping](processing/codex-naming-map/cursor-codex.md) and review rounds in `processing/codex-naming-map/`. At `ready-for-human`, stop. A human must mark this revision `done` and authorize execution before a worker can apply it.

<a id="known-gap"></a>

## Worktree activity

The [cleanup playbook](processing/worktree-audit/skills/poteto-mode/playbooks/worktree-cleanup.md) supplies Codex activity to `worktree-audit.sh` through standard input. The audit needs Bash and `jq`. If the agent cannot check all relevant threads, the script must withhold `safe` for the affected worktrees. See [C-07](processing/codex-naming-map/review_comments_20261212_191910/01-完备性.md) for the original gap.

## Assemble

From the repository root, copy the verified `codex-naming-map/tree/` Git tree into an empty destination. Use the tree ID from its verdict.

```sh
git read-tree --prefix=releases/codex-noCloud/output/ -u <accepted-tree>
```

## Final check

Run the [read-only delivery check](../../stages/pstack/check/requirements.md) against `output/` and the stage verdicts. Confirm that the output tree ID matches the accepted tree. Report every gap and stop delivery if any remain.
