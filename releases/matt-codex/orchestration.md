# Matt skills for Codex

Build `output/<skill>/` for explicit use in Codex. Use the pinned [Matt checkout](../../sources/mattpocock-skills/). Include every skill published in its [plugin manifest](../../sources/mattpocock-skills/.claude-plugin/plugin.json) plus `writing-beats`, `writing-fragments` and `writing-shape` from `skills/in-progress/` if unpublished.

## Build

Follow the [shared build and verification steps](../shared/build.md).

| Step | Input | Result |
| --- | --- | --- |
| [Select skills](../../stages/matt/extract/requirements.md) | Pinned checkout, manifest and writing selections above | `extract/` |
| [Require explicit calls](../../stages/matt/codex-skill-invocation/requirements.md) | `extract/` | `codex-skill-invocation/` |
| [Set project work paths](../../stages/matt/agent-conventions/requirements.md) | `codex-skill-invocation/` | `agent-conventions/` |

## Assemble and check

Copy the final accepted tree to `output/` using the tree ID in its verdict. Preserve paths, contents and modes.

For the read-only final check, trace each verdict back to the pinned selection. Confirm that the output tree ID matches the last accepted result and that each selected skill appears once with explicit calls and the approved paths. Report gaps and stop delivery.
