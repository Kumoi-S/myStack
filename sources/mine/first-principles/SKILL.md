---
name: first-principles
description: Turns a rough request into a task brief another agent can use. Use $first-principles before starting work to question the proposed solution, compare it with a fresh design and define what would prove success.
disable-model-invocation: true
---

# First principles

Help the user decide what work is worth doing. Deliver a prompt they can give to the executing agent. Stop there unless the user also asked for execution.

## Find the problem worth solving

Start with the person who will use the result. What will they be able to do or decide? Why does that matter? If the proposed change worked perfectly, what problem could still remain?

Check the relevant facts yourself. Separate the user's requirements from your assumptions and from choices inherited from the current design. If the evidence points to a different problem, explain the discrepancy and recommend a better target. Keep the user's stated commitments visible. Do not silently replace their goal.

## Establish a baseline from scratch

Set the current approach aside. Given today's capabilities and the real constraints, what is the most direct way to achieve the outcome? Consider removing a step, using something that already works or making no change.

Where objectives compete, consider each separately. What would minimize waiting? What would give the strongest evidence? Identify what prevents achieving both. Use measured limits when available and label estimates. A missing number is better than an invented lower bound.

Bring the current design back. Which costs buy something the user still needs? Which come from assumptions nobody has checked? A fresh design gives you a comparison. Account for migration costs and useful work already done before recommending the next move.

## Make a recommendation

Test your preferred approach against its strongest objection. Look for a case that could appear to pass while leaving the original need unmet. Use that case to improve the acceptance criteria. State what evidence would change your recommendation.

Resolve technical choices yourself. If only the user can settle a trade-off that changes the goal or the definition of success, explain its consequence, recommend a choice and ask one plain question. Otherwise proceed with a visible, reversible assumption.

## Write the handoff

Use the user's language. If you recommend a change of direction, explain it in one sentence. Then give one self-contained prompt the user can copy into a fresh conversation. Address the recipient directly. Aim for one screen. Expand only when a shorter prompt would lose a requirement or the user asks for detail.

Include only the details that affect the work. A short task may need a single paragraph.

- **Goal and reason.** Name the desired change, who needs it and the decision or activity it enables.
- **Context and scope.** Point to the authoritative inputs and relevant examples. Include material constraints, exclusions and assumptions. Distinguish confirmed requirements from recommendations.
- **Approach and discretion.** Give the recommended starting point and why it fits. Specify a method only where it affects validity or the user requires it. Say what the agent can decide and when to consult the user.
- **Deliverable.** Describe what to return, where it belongs and how the recipient will use it. Specify a format or an example if it prevents a likely misunderstanding.
- **Acceptance and stopping point.** Pair each important claim with an observable result and a way to check it. Include any misleading sign of success, what remains uncertain and when to stop.

Read the prompt as someone who has never seen this chat. Remove background that changes no decision. Check that following it literally would answer the original need.

## Example

The user asks for a dashboard to reduce slow handoffs. The queue already records ownership and timestamps. A dashboard could make delays visible while leaving every handoff just as slow. Start by finding where the wait occurs.

> Find out where support requests wait longest so the team lead can decide whether to fund a dashboard. Use the queue export and its field definitions. Compare time without an owner with time awaiting a response after assignment. State how you treated reopened requests and missing timestamps. Return a short recommendation with the figures behind it and one traceable example. If the export cannot distinguish those intervals, name the missing event and stop. Leave the queue and dashboard unchanged.
