# Normalize pstack agent work paths

Read the input tree and write the intermediate output, both as specified by the release. Paths in the tables are relative to the input tree; verify the calls against that tree. Resolve `.agents/` paths from the target checkout root.

| Workflow | Current path | New default |
| --- | --- | --- |
| Decision log (`skills/show-me-your-work/SKILL.md`) · [guide](../../../sources/cursor-plugins/harness/pstack/claude-code/docs/guide/07-overnight.md) | `decisions.tsv` or `.audit/<task-slug>.tsv` | `.agents/decisions.tsv` or `.agents/audit/<task-slug>.tsv`. Use the same log on pickup. |
| Hillclimb (`skills/poteto-mode/playbooks/hillclimb.md`) | `decision.tsv` | `.agents/decision.tsv` |
| Pause and resume (`skills/poteto-mode/playbooks/pause-safely.md`) | `/tmp/<slug>-resume.md` | `<os.tmpdir>/<slug>-resume.md` |
| Arena (`skills/arena/SKILL.md`) | Worktree or `/tmp/arena-<slug>/candidate-<n>/` | Worktree first, then `<os.tmpdir>/arena-<slug>/candidate-<n>/` |
| Prototype (`skills/poteto-mode/playbooks/prototype.md`) | Isolated scratch directory | `.agents/prototype/` for standalone prototypes. Use a separate Git worktree when the prototype needs the project's source layout, build, or runtime. |
| Verification (`skills/create-verification-skill/SKILL.md` and `skills/maintain-verification-skill/SKILL.md`) | Run notes and proof at skill-defined paths | Keep run notes and proof in `.agents/verify-<app>/<run-id>/` through teardown. |
| Notes, the sample app in [the feature map](../../../sources/cursor-plugins/harness/pstack/claude-code/skills/create-verification-skill/references/feature-map-example/README.md) (`skills/create-verification-skill/references/feature-map-example/`) | `/tmp/notes-verify-$RUN_ID` and per-feature proof paths | Use `<os.tmpdir>/notes-verify-$RUN_ID` for disposable app data. Set `PROOF_DIR` to the absolute path of `.agents/verify-notes/$RUN_ID`. Use it in `create-note.md` and `search.md`. |
| Statechart (`skills/statechart/SKILL.md`) | Scratch directory outside the repo | `<os.tmpdir>/statechart-<run-id>/`. Honor `--out`. |
| Ketchup video (`skills/ketchup-video/SKILL.md`) | Render outside the repo | `<os.tmpdir>/ketchup-video-<run-id>/` |

## Examples

| Source | Original | Replacement |
| --- | --- | --- |
| Decision log (`skills/show-me-your-work/SKILL.md`) | Keep it at `decisions.tsv` in the work dir, or `.audit/<task-slug>.tsv` when several efforts run at once, and leave it out of git. | Keep it at `.agents/decisions.tsv`, or `.agents/audit/<task-slug>.tsv` when several efforts run at once, and leave it out of git. |
| Pause and resume (`skills/poteto-mode/playbooks/pause-safely.md`) | For the compaction trigger write it to a file like `/tmp/<slug>-resume.md`. | For the compaction trigger write it to a file like `<os.tmpdir>/<slug>-resume.md`. |
| Prototype (`skills/poteto-mode/playbooks/prototype.md`) | Build throwaway in an isolated scratch dir, separate from production source. | Build a standalone prototype in an isolated directory under `.agents/prototype/`. Use a separate Git worktree when the prototype needs the project's source layout, build, or runtime. |
