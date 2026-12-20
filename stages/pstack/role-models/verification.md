# Check role selection

Compare the tree with its input and apply the [setup checks](../setup-worksheet/verification.md) as part of this verification. Record the input and result tree IDs and the files checked, including the setup checks, in the role-models verdict.

- Confirm that `skills/setup-pstack/` is still the personal setup skill selected by `extract` and that its callers use the same target name
- Trace a code task, a review, an arena and a local worker from the global pstack block to dispatch
- Check an absent block, one deleted role and a saved override. The first two use the corresponding starting values from the setup skill
- Confirm that explicit model and effort values are passed separately and that no global budget is applied twice
- Both aliases omit model and effort on the first subagent call and on retry. No inheritance probe, explicit parent pair or forced agent switch appears there. A separate CLI process still receives its model and effort
- A repeated alias counts as a seat but cannot supply a second distinct model. When a judge runs, it differs from the parent by vendor. A deterministic evaluation can complete without a judge, and the report says that the judge was skipped. When blind evaluation runs, it also checks candidate identity and judge family. An unavailable model cannot silently change vendor
- Help and callers agree with the direct role-table setup. Only setup may consult a previous role file for migration. Check unrelated files and Git modes against the input
