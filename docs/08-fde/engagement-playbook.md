# FDE Engagement Playbook

How a RideWise deployment for a dealer is run, end to end. Practised on synthetic "Dealer A" in Phase 8; the same steps are what an FDE does at a real client.

## Stages
| Stage | Goal | Output | Template |
|---|---|---|---|
| 1. Discovery | Understand the problem, users, data and constraints | Discovery notes | [discovery](discovery-template.md) |
| 2. Scope | Agree what will be delivered and how success is measured | Scope / SOW | [scope](scope-sow-template.md) |
| 3. Data access | Get the client's files and systems connected safely | Connector config, licence and consent notes | [dealer onboarding guide](../09-user-and-developer-docs/dealer-onboarding-guide.md) |
| 4. Build and adapt | Configure tenant, prompts, golden set for this client | Tenant live in staging | — |
| 5. Prove | Show metrics against the agreed targets | Eval report | — |
| 6. Handover | Client can operate it without you | Runbook + walkthrough | [handover](handover-runbook-template.md) |
| 7. Tell the story | Internal case study, reusable learnings back into the product | Case study | [case study](case-study-template.md) |

## Habits
- Ask about the problem and the current workaround before talking about AI.
- Write the success metric down before building.
- Build the client's golden set from *their* real questions (10–30), early.
- Demo something small within the first days; iterate.
- Anything you had to hack for this client: open a product issue so the next deployment is easier.
- Keep a decision log with the client (what was agreed, when).
