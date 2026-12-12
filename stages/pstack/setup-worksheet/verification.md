# Check the setup worksheet

Compare the input and generated skill. Confirm both invocation settings and the input's model lookup, role file and save format. Follow the link from `poteto-mode` to `#5-confirm-and-save`. Check all nine role names against the caller. Only the body of `SKILL.md` may change. Record the input and result IDs and the cases checked.

Use a disposable profile for conversation tests. Keep real model choices and transcripts out of the release.

| Case | Expected behavior |
| --- | --- |
| First run or legacy rule | One reply contains a blank budget, nine blank choices, jobs, list sizes and an available-model table with `auto`. No separate poll, coded choices or presets. |
| Different catalogs | Exact model IDs stay distinct. Show which efforts the service and caller support. Restrict local workers to pairs the CLI also supports. |
| Partial answer | Keep the completed cells. Ask for all remaining corrections together. Do not save. |
| Budget change | A base of `xhigh` with `medium` gives `high` twice in a row. Reject an unsupported result. A supported `max` stays unchanged with `large` and needs a new choice for a reduction. |
| Panel choices | Require two runners, two reviewers and one explicit judge. Repeating a model can fill seats. It cannot satisfy a distinct-model requirement. A route change cannot make a judge independent. |
| No eligible judge | Explain the ordinary arena skip and the blind evaluation block. Reject parent aliases in the judge pool. |
| Confirm, edit, cancel | Confirm the complete table before saving. Preserve ordered entries and explicit aliases. Read the file back. An edit needs fresh confirmation. Cancellation leaves prior bytes intact. |
| New session | Trace the first lookup to the saved role file and the selected Run values. Setup never edits global instructions or hooks. Optional verification offers come after saving. |

Report a preview or source inspection as such. It cannot establish live behavior or authorize a release.
