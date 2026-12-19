# Normalize pstack work paths

In the release's copy of the agents and skills, trace each artifact through creation, use, pickup and cleanup. Update callers, examples and linked instructions together. Resolve `.agents/` from the target checkout root and `<os.tmpdir>` from the host.

| Artifact | Default |
| --- | --- |
| Decision trail | Use `.agents/decisions.tsv` or `.agents/audit/<task-slug>.tsv` for parallel efforts. Resume with the same log. Keep it out of Git. |
| Hillclimb log | Use `.agents/decision.tsv`. |
| Resume note | Use `<os.tmpdir>/<slug>-resume.md`. |
| Arena candidate | Prefer a worktree. Fall back to `<os.tmpdir>/arena-<slug>/candidate-<n>/`. |
| Prototype | Use `.agents/prototype/` for standalone work. Use a separate Git worktree if it needs the project's source layout, build or runtime. |
| Verification notes and proof | Retain `.agents/verify-<app>/<run-id>/` through teardown. Keep disposable app data separate. |
| Statechart and video rendering | Use `<os.tmpdir>/statechart-<run-id>/` and `<os.tmpdir>/ketchup-video-<run-id>/` respectively. |

In the Notes verification example, put disposable app data in `<os.tmpdir>/notes-verify-$RUN_ID`. Set `PROOF_DIR` to the absolute path of `.agents/verify-notes/$RUN_ID` and use it for every feature's proof.

For each rendering mode, honor explicit output choices such as `--out`. When a tool defaults to writing beside its input, pass the scratch destination explicitly. Preserve any empty-directory requirement and isolate setup or build side effects in a separate temporary copy when needed. Keep descriptions of the underlying tool's defaults accurate.
