# Worktree activity before cleanup

Independent verification for the current run.

- Input `a0ad325ac0b437201889623d4b3cb10515f8e8c2`
- Result `7495a8711f57f997c35eb5ccb7ad706d00494cec`

The cleanup playbook and audit script preserve the activity input rules. `bash -n` and `stages/pstack/worktree-audit/test.sh` passed with the current script.
