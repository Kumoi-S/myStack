# Matt skills for Codex

Build a directory of skills for explicit use in Codex. Start with the [Matt submodule](../../sources/mattpocock-skills/) at the commit pinned by this repository.

## Build

Paths in the table are relative to `processing/`. For each adaptation, copy the preceding result with its Git modes and edit the copy. After each step, an independent verifier applies the stage's `verification.md`. Stop on a missing input or a failed check.

Save the verdict in `processing/verification/<stage>/result.md`. Record the source commit for extraction and the input tree ID for each adaptation. Record the output tree ID as `Result`.

| Step | Input | Result |
| --- | --- | --- |
| [Select the published skills and three writing skills](../../stages/matt/extract/requirements.md) | Pinned submodule | `extract/` |
| [Set project work paths](../../stages/matt/agent-conventions/requirements.md) | `extract/` | `agent-conventions/` |
| [Require explicit calls](../../stages/matt/codex-skill-invocation/requirements.md) | `agent-conventions/` | `codex-skill-invocation/` |

## Assemble

From the repository root, copy the accepted `codex-skill-invocation/` Git tree into an empty destination. Use the tree ID from its verdict.

```sh
git read-tree --prefix=releases/matt-codex/output/ -u <accepted-tree>
```

## Final check

Read the verdicts and compare `output/` with the accepted tree, including file modes. Each selected skill must appear once and use explicit calls and the approved paths. Report any gap and stop delivery. Leave the files and approvals unchanged.
