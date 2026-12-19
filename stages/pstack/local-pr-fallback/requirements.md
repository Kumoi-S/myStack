# Make the PR procedure available as a skill

Locate the shared PR-opening procedure and its callers in the release's working copy. Preserve the upstream procedure for repositories with a configured Git remote.

1. Give the procedure one home in `skills/open-a-pr/SKILL.md`. Reuse an equivalent skill if present. Stop on an unrelated name collision.
2. Set `name: open-a-pr`, a short description and `disable-model-invocation: true` in the frontmatter. Remove the old playbook entry and any claim that this runs after every playbook.
3. Redirect all existing callers and documentation links to the skill. Keep the caller's conditions for opening a PR.
4. For a repository with no configured Git remote, direct the skill to merge the work branch into the intended local base branch with `git merge` and report the result.
