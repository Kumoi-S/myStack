# Matt skills for Codex

Build a directory of skills for explicit use in Codex. Start with the [Matt submodule](../../sources/mattpocock-skills/) at the commit pinned by this repository.

## Build

Paths in the table are relative to `processing/`. For each adaptation, copy the preceding result with its Git modes and edit the copy. After each step, an independent verifier applies the stage's `verification.md`. Stop on a missing input or a failed check.

Save the verdict in `processing/verification/<stage>/result.md`. Record the source commit for extraction and the input tree ID for each adaptation. Record the output tree ID as `Result`.

| Step | Input | Result |
| --- | --- | --- |
| [Select the published skills and three writing skills](../../stages/matt/extract/requirements.md) | Pinned submodule | `extract/` |
| [Require explicit calls](../../stages/matt/codex-skill-invocation/requirements.md) | `extract/` | `codex-skill-invocation/` |
| [Set project work paths](../../stages/matt/agent-conventions/requirements.md) | `codex-skill-invocation/` | `agent-conventions/` |

## Assemble

Copy the accepted `agent-conventions/` tree to `output/`. Use the tree ID from its verdict. For an empty destination, run this command from the repository root.

```sh
git read-tree --prefix=releases/matt-codex/output/ -u <accepted-tree>
```

For a rebuild, replace the previous output only if it still matches its recorded tree. The new copy must match the accepted tree, including paths and modes.

## Final check

Read the verdicts and compare `output/` with the accepted tree, including file modes. Each selected skill must appear once and use explicit calls and the approved paths. Report any gap and stop delivery. Leave the files and approvals unchanged.
