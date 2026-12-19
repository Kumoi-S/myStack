# Prepare a staged release

Start at the release's `orchestration.md`. Resolve every source at the repository revision being built. Check submodule commits against the Git links. Use the build table for the order, inputs and destinations. Paths in the table start at `processing/` unless marked otherwise. The final `output/` lives at the release root.

## Run a stage

1. Give the builder the row's inputs, destination and linked `requirements.md`. For an adaptation, copy the preceding accepted tree with its Git modes when the stage is ready to edit it. Keep the input intact. Replace an existing result only if it still matches its recorded tree.
2. Find the affected behavior throughout the current input, including examples, callers and supporting files. Follow moved or renamed references. Preserve unrelated changes from upstream. If the input already meets a rule, leave it unchanged and identify the evidence. Stop on a missing required input or an unresolved conflict.
3. Generate any helpers for this run from the stage instructions and current inputs. Keep them outside the candidate. Previous scripts, results and reviews can help locate a change. If a helper conflicts with the instructions, regenerate it and rerun the affected work.

## Verify the handoff

Give an independent verifier the same inputs, the candidate, `requirements.md` and `verification.md`. The verifier derives expected results from the requirements and inputs independently of the builder's code. Compare the full change, including Git modes. Check both missed cases and unrelated edits.

Save the verdict and supporting evidence in `processing/verification/<stage>/result.md`. Record `Input` (source commit for extraction, preceding tree ID for adaptations), any additional source revisions and `Result` (candidate tree ID). Use full Git IDs. Keep drafts and run records outside the candidate.

Advance only after a pass. Stop on a failed check, missing evidence or required human review. If an input, rule or result changes, recheck the affected stage and any dependent decisions before relying on them. The final check is read-only. Report gaps and return them to the responsible stage.
