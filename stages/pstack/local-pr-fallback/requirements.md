# Extract the PR procedure and add the local fallback

Use the convention-adjusted agent and skill tree specified by the release as input and write `./output/`.

1. Move the [Opening a PR procedure](../extract/output/skills/poteto-mode/playbooks/opening-a-pr.md) from `skills/poteto-mode/playbooks/opening-a-pr.md` to `skills/open-a-pr/SKILL.md`. Carry over the procedure from that input tree.
2. Set `name: open-a-pr`, a short `description`, and `disable-model-invocation: true` in the skill frontmatter.
3. Update existing calls to use pstack's named-skill wording, such as `Run the **open-a-pr** skill.`
4. Remove `Opening a PR` from the Playbooks section in `skills/poteto-mode/SKILL.md`. Omit `Invoked at the end of every other playbook.` from the extracted skill. Update documentation links to point to the new skill.

Append the following fallback to the skill.

> If the repository has no configured Git remote, merge the work branch into the intended local base branch with `git merge` and report the result.

## Check

核对旧调用位点都改到独立技能、远端与本地分支语义仍按本阶段要求、不留旧引用；未核实就停。
