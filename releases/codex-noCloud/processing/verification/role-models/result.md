# Role choices before dispatch

Independent check passed on 2026-12-12.

- Input `eecf1529cf081793276b62dba91b2af887763003`
- Result `8cb4bf83050553e184a13369635dad1866d30485`

The verifier traced the instructions without running setup or changing a user's files. The 26 changed files remove preset models and automatic substitutions. The other 560 files and all five executable paths match the input.

| Case | Result |
| --- | --- |
| First setup or a legacy file | The budget and nine roles start empty. |
| Partial answer or cancellation | The original file stays unchanged. |
| Two runs with a medium budget | A base effort of `xhigh` gives `high` both times. |
| Missing or unavailable choice | Dispatch stops for setup. Only an explicit alias uses the parent. |
| Named race arm | The worker keeps the requested model on retry. |
| Blind evaluation | The candidates need distinct models and the judge must be independent. |

The first check found that `interrogate` could start with one reviewer. The revised setup and dispatch rules require two entries. In a multi-model review, two parent aliases or two effort levels on one model still count as one model. The second check accepted two distinct models and blocked unknown identities.
