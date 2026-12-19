# Codex agents and skills

Independent verification passed on 2026-12-19.

- Input `e30897e8f3bfdb51e8e75eab62d8372cc072c7fd`
- Map `4136487ae236740ac8a74af8b97bb0f485dff586`
- Review `review_comments_20261219_1715/02`
- Result `a1389f5ed4c6971714f0ea4109a22df979ed3acb`

The writing review and completeness review cover the same current mapping text and input. The selected setup skill was already chosen at extraction from `sources/mine/setup-pstack-models/`, so the output does not depend on a final manual overlay. The mapping changes and Codex adaptations were checked on the resulting output.

The output contains 65 skills and two TOML agents. The local setup skill owns the complete per-role table, accepts direct model and effort edits, and does not ask for or save a global budget. Existing callers retain the `setup-pstack` name.

The minimal-change and single-source checks passed for the declared release. This review covered the files and tool signatures. It did not read private history.
