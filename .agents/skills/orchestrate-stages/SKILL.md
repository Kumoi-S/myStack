---
name: orchestrate-stages
description: Run release stages with fresh subagents while the main agent verifies results and coordinates handoffs.
disable-model-invocation: true
---

# Orchestrate stages

Read the selected release's `orchestration.md`. Resolve the explicit source, stage and input/output references. A directory name or position in the tree never implies ordering. If a shared prerequisite is referenced, read it directly; do not infer a release from shared.

```text
FOR each runnable stage in the requested release order
    IF stage requirements or a hard input is missing: report it and STOP
    READ the stage requirements; follow its assignments and checks
    If no delegation is specified, dispatch one fresh worker for the stage
    VERIFY actual output against the stage requirements and applicable user instructions
    IF corrections are needed, hold downstream work and use the stage's correction rules
    IF still unmet, unverified, or awaiting human action: hand back the artifact and STOP

IF the requested scope reaches the final check
    REVIEW the release goals, declared gaps, actual deliverables and acceptance evidence
    IF anything is missing, incomplete or unverified: report each item and STOP delivery
    ELSE report the accepted artifact; publication and installation are separate actions
```

Start each new stage worker without forking. Give it the explicit inputs, applicable user instructions and the stage requirements. For a same-stage correction, use the stage's explicit rule, otherwise send it back to the responsible worker and recheck. Do not turn planned gaps into runnable stages, overwrite approved artifacts, or let a final check mutate anything or approve on a human's behalf. Inspecting a release is not authority to execute its stages.
