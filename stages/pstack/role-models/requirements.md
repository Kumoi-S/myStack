# Set pstack models by role

Start from the tree with local workers. Its `skills/setup-pstack/` is already the personal setup skill that `extract` selected from `sources/mine/setup-pstack-models/`. Keep that implementation unchanged. Do not restore the upstream global-budget workflow.

## Setup

Use [setup-worksheet](../setup-worksheet/requirements.md) as the behavior reference for the selected setup before adapting callers. The setup skill owns the pstack block in the user's `$CODEX_HOME/AGENTS.md`; only it can edit that block, and only after the user confirms it. It stores the user's explicit per-role model and effort values. There is no global budget to apply or recompute.

## Dispatch

1. Remove the fixed `model` from `agents/poteto-agent.md`. Keep the parent's path to the active `poteto-mode/SKILL.md`. Preserve the upstream division of work between the parent and delegates.
2. In `poteto-mode`, its playbooks, `arena`, `interrogate`, `swarm` and other callers, take each role from the pstack block in the global instructions. Use the setup skill's starting table only when the user block is absent or the role is missing. Keep the author's job adjustments for non-panel roles and the `xhigh` ceiling. Keep each panel seat's own effort. Locate the table by its purpose.
3. Split an explicit choice at the last hyphen. Pass the ID and effort separately. For `auto` or `inherit-parent`, omit both arguments on subagent calls, including retries. Do not probe inheritance or change the agent type. For a separate CLI worker, keep the local launch rules and named race overrides. Resolve inherited settings for that process before launch.
4. Keep at least two runners and two reviewers. Count each alias as a seat. Resolve identity only for diversity or independence checks. When an evaluation requires a judge, use the first eligible judge from another vendor. Preserve the upstream condition that deterministic checks can decide an evaluation without a judge. Keep blind evaluation and multi-model review requirements when those workflows run. Keep same-family fallback within the effort limit. Report any fallback. If no valid choice remains when a judge is required, ask the user.
5. Align `poteto-help` and examples with the direct role-table setup. Keep verification skills as separate commands. Remove rules specific to retired upstream models. Do not restore the separate model file, confirmation marker or inheritance probes during naming. Leave tool names for the naming stage.

Preserve unrelated files and Git modes. Hand the tree and the setup check to the independent verifier.
