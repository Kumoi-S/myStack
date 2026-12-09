# myStack

Use this repository to maintain personal `~/.agents` collections.

## Sources and stages

- Keep upstream repositories and original material in `sources/`. Keep the personal Skills you maintain in `sources/mine/`. Do not run stages on those Skills. After checkout, run `git submodule update --init --recursive`.
- Use `stages/<suite>/<responsibility>/requirements.md` as the only instructions for running that stage. Specify the inputs, outputs, and steps. Name stages by responsibility, not by position in a sequence.
- Keep only reusable instructions, reference standards, and scripts in `stages/`. Keep run settings, drafts, outputs, and acceptance records out of it.
- Specify what to check, what passes, and what evidence to use in the stage's `verification.md`. An independent verifier checks the result.
- Do not change stage requirements unless the user asks.

## Releases

- Start each release at `releases/<name>/orchestration.md`. Specify the sources, stage requirements, inputs passed between stages, stage order, and final outputs. The release name does not limit which sources it can use.
- Save intermediate outputs, drafts, and acceptance records that need to be kept in the release's `processing/` directory. Put final outputs in `output/`. Do not mark intermediate outputs as deliverable before they pass the final check.
- A release can refer directly to shared setup instructions in `releases/shared/`. Do not publish `shared/` as a release or nest shared instructions.
- Stop at a stage if a required dependency is missing, the result fails verification, or a human review is required. List required capabilities that are not yet implemented under the release's known gaps if earlier stages can still run.
- The final check is read-only. Check the release goals, outputs, and acceptance evidence. Report gaps and stop delivery. Do not perform missing work or sign off for someone else.

## Tools

- Find tools in `tools/`. Run `uv sync --locked` from the repository root to create `.venv`. Use `uv run` to run Python scripts.
- Use `prompting-guides/` for reference.

## Commit & PR

- Create a work branch from `main`. Merge through a PR. Do not commit directly to `main`.
- Commit often. Keep each commit focused on one logical change.
- You can abandon an approach and start a new branch from `main`. Keep failed attempts for later review if useful. Do not merge them just to keep the record.
- When an initial implementation of the intended feature is in place, push the branch and open a Draft PR automatically. Add commits for further work and review fixes. Do not rebase pushed commits by default.
- Finish the changes and check your work. Include related outputs and acceptance records in the same PR. A human decides when to mark it Ready for review and request formal review.
- Merge only after a human explicitly agrees to merge the current version and the required CI checks pass. Use **Rebase and merge** into `main`. Then delete the work branch.
- Use lowercase English and hyphens in branch names. Describe the goal. A type prefix is optional. Use a number to distinguish separate attempts at the same goal if needed.

## Writing

- Prefer [STE-100](https://asd-ste100.org/about.html) or plain English. Use short sentences, active voice, and consistent terms.
- Do not end Chinese paragraphs or list items with `。`.
