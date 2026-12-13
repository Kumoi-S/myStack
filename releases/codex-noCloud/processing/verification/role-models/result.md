# Role selection in Codex

Independent check passed on 2026-12-13.

- Input `b957362be9ec7852e6689cdd786bb54b702d508c`
- Result `8d53a688f65603c104edb48aa28d7f062ef6562c`

The reviewer compared all 586 paths with the local worker tree. The two invocation settings and five executable paths match. The 26 edited files cover the delegate, setup, help, role callers and eleven playbooks. Both the minimal-change and single-source checks passed.

## Setup

The [setup skill](../../role-models/skills/setup-pstack/SKILL.md) changed from subtree `086b9d958d3c197c2986efcc6e11122897425571` to `31479a391d34ab264a5707acbe63ae198c73d3f0`. Its header, adapter and invocation policy match the input. The reviewer checked the nine defaults and each panel seat against the [setup requirements](../../../../../stages/pstack/setup-worksheet/requirements.md). The first review caught missing instructions to use full names, flag unavailable choices and use the family rule in `$arena`. The revised instructions passed.

Standalone Codex 0.177.3 ran the intermediate skill in disposable profiles. The test supplied the five available model IDs and levels from the local catalogs. It did not test live service discovery inside setup.

| Case | Observation |
| --- | --- |
| First use | The first turn asked for the budget and stopped. The next turn showed the jobs, choices, aliases and destination. No file changed until confirmation. |
| Budget | Feature effort was xhigh, high and medium at large, medium and small. Workers used high, medium and low. DeepSeek and GLM used max, high and low. |
| Repeat | A fresh session read the saved choices. Two large saves produced identical bytes, including the RTK text. Setup stopped after confirmation. |
| Edits | The proposal kept aliases and their order, restored a missing role, rejected Astra max and requested fresh confirmation after a change. |
| Legacy | Explicit import applied medium once to the Base choices and kept the previous file. |
| Stop | Cancellation and malformed or duplicate markers left the files unchanged. |

A Windows permission error interrupted some file snapshots. Fresh runs recovered the first save, repeat and import evidence. For the alias edit and repeat-medium case, the reviewer verified the proposals only. Silence and concurrent edits were checked against the instructions.

## Callers

- [Dispatch](../../role-models/skills/poteto-mode/SKILL.md#subagents) reads the global block. An absent block uses the nine defaults. A missing line uses its budgeted default. The saved choices already include the budget. An explicit subagent alias omits both arguments even on retry. The parent still passes its active skill path.
- [Local workers](../../role-models/skills/swarm/SKILL.md#launch-and-recovery) resolve the pair for the separate process. A named race arm keeps its own model on retry.
- The reviewer traced feature work, bug fixes, judgment, verification and both panels. The first pass caught a missing independence check after fallback and an unconditional skip when no judge qualified. The corrected dispatch repeats the diversity check. [Arena](../../role-models/skills/arena/SKILL.md#phase-c-cross-judge) asks for another choice before proceeding. Only the user can waive its second opinion. [Blind evaluation](../../role-models/skills/poteto-mode/playbooks/eval.md) always needs a judge from another vendor than the parent and outside each candidate family.

The caller checks traced the instructions. They did not run a live multi-vendor contest.
