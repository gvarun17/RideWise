# AI Guardrails

## Input guardrails (before the agent)
| Check | Action |
|---|---|
| Length > 2,000 chars | Reject with a friendly message |
| Known injection patterns, role-play jailbreaks | Flag; answer with the normal policy; log for review |
| Off-topic (not two-wheelers, buying, ownership) | Short refusal + what RideWise can do |
| Requests to tamper with emissions, speed limiters, safety gear | Refuse |
| PII in the message | Redact before tracing |

## Output guardrails (before streaming the final answer)
| Check | Action |
|---|---|
| Every price in the answer matches a tool result or DB row for that model and city | Otherwise replace with the DB value or remove and log |
| Every factual sentence has at least one citation | Otherwise regenerate once, then fall back to template card |
| No other tenant's data referenced | Block and alert (should be impossible with RLS) |
| No more than 3 recommendations | Trim |

## Implementation
Plain Python validators first (fast, testable). Optionally compare with a library (Guardrails AI or NeMo Guardrails) in Phase 7 and record findings in `notes/phase-7.md`.

## Tests
`eval/golden/adversarial.jsonl`: at least 30 cases covering T1, T2, T4, T6 from the [threat model](threat-model.md). Runs in CI from Phase 7.
