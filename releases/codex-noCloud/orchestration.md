# pstack for local Codex sessions

Build `output/agents/` and `output/skills/` for Codex Desktop. Run workers locally and schedule follow-ups in the same thread. Exclude event wake and the webhook-only `make-bot-ui` skill. The target needs Codex CLI, the Visualize plugin for `$visualize`, Bash and `jq` for worktree audits.

Use these sources at the revision being built.

- From the pinned [Cursor plugins checkout](../../sources/cursor-plugins/), take the [pstack Claude Code distribution](../../sources/cursor-plugins/harness/pstack/claude-code/) and [Team Kit skills](../../sources/cursor-plugins/cursor-team-kit/skills/) `deslop`, `control-ui`, `control-cli` and `verify-this`.
- Use the repository's [create-skill snapshot](../../sources/etc/create-skill/SKILL.md) for skill authoring and the pinned [upstream call definitions](../../sources/cursor-plugins/pstack/docs/harness/claude-code.md) for naming.

## Build

Follow the [shared build and verification steps](../shared/build.md).

| Step | Input | Result |
| --- | --- | --- |
| [Select agents and skills](../../stages/pstack/extract/requirements.md) | Pinned distribution and Team Kit selections above | `extract/` |
| [Set project work paths](../../stages/pstack/agent-conventions/requirements.md) | `extract/` | `agent-conventions/` |
| [Handle repositories without a Git remote](../../stages/pstack/local-pr-fallback/requirements.md) | `agent-conventions/` | `local-pr-fallback/` |
| [Schedule same-thread follow-ups](../../stages/pstack/codex-heartbeat/requirements.md) | `local-pr-fallback/` | `codex-heartbeat/` |
| [Bundle Cursor's authoring skill and adapt charts](../../stages/pstack/codex-skill-tools/requirements.md) | `codex-heartbeat/` and the create-skill snapshot | `codex-skill-tools/` |
| [Require explicit calls](../../stages/pstack/codex-skill-invocation/requirements.md) | `codex-skill-tools/` | `codex-skill-invocation/` |
| [Run workers locally](../../stages/pstack/local-worker-fallback/requirements.md) | `codex-skill-invocation/` | `local-worker-fallback/` |
| [Require a model choice for each role](../../stages/pstack/role-models/requirements.md) | `local-worker-fallback/` | `role-models/` |
| [Check worktree activity before cleanup](../../stages/pstack/worktree-audit/requirements.md) | `role-models/` | `worktree-audit/` |
| [Map the remaining Codex calls](../../stages/pstack/codex-naming-map/requirements.md) | `worktree-audit/` and the upstream call definitions | `output/` |

Keep the [mapping](processing/codex-naming-map/cursor-codex.md) and both reviews in `processing/codex-naming-map/`. Start the output copy only after both reviews pass on the same map and inputs. Apply the reviewed mapping to that copy and verify the resulting files independently.

<a id="known-gap"></a>

## Worktree activity

The cleanup playbook supplies activity to the audit script. If the agent cannot check all relevant threads, the script must withhold `safe` for the affected worktrees.

## Final check and review

Run the [read-only delivery check](../../stages/pstack/check/requirements.md) against `output/` and the stage verdicts. Match the output tree ID to the naming result. Have an independent verifier check the report. In `processing/verification/check/result.md`, record the output tree ID as `Result` and the naming verdict's Git blob ID as `Evidence`.

Check the local commit against this plan, the source selection and the recorded results. Use a fresh run ID for each attempt. Keep changes local until all checks pass for this tree. Include the final files, evidence and the changes from the last intermediate tree in the Draft PR for human review. Recheck any changed result before pushing it. Installation and publication require separate instructions.
