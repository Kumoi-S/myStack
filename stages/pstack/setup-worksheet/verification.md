# Check setup

Compare the adapted skill with the upstream input. Check that each change follows the [adaptation requirements](requirements.md). Verify the header, adapter, invocation settings, file modes and unchanged upstream instructions. Compare every role, default and list position with the [role defaults](requirements.md#role-defaults). Record the input and result IDs. Use a disposable profile for conversation tests.

| Case | Expected behavior |
| --- | --- |
| First setup | Ask for the budget in chat and end the turn. After the reply, show the proposed jobs, models and available choices including `auto`. Ask one question and wait. No question tool or shorthand. |
| Budget change | At large, medium and small, Astra starts at xhigh, high and medium for a feature. The swarm starts at high, medium and low. Repeating a budget keeps the same choices. |
| Service levels | DeepSeek Flash and GLM use max for the top step, high one step down and low when medium is missing. Reject max for Astra. No level above xhigh appears on the budget ladder. |
| Edits | Preserve list order, aliases and unaffected roles. Show any same-family adjustment. Ask for one unresolved choice at a time. Never probe inheritance. |
| Existing choices | Retain overrides from the block. A deleted line uses its default. Offer a confirmed legacy table only if the block is absent. Leave the old file intact. |
| Save | Confirm the entire proposal. Create or replace one marked block. Repeat and compare bytes outside the block, including RTK. Never append a skill search rule. |
| Stop | Cancellation, silence, malformed markers or a changed proposal without fresh confirmation leave all files untouched. |
| Completion | Setup ends after the global configuration is written and read back (currently step 6), even in a project with no verification skills. It neither checks for them nor offers to create them. |
| New session | Check the saved lines against the caller rules. |

Report a preview as a preview. It does not establish live behavior or authorize a release.
