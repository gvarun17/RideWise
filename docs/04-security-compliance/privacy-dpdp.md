# Privacy (DPDP Act, 2023) — Engineering Notes

**Status:** Engineering draft for a learning project. Not legal advice; get it reviewed before any real users.

## Personal data handled
| Data | Where | Purpose | Retention |
|---|---|---|---|
| Lead name and phone | `leads` (encrypted columns) | Dealer contacts buyer for a test ride | 90 days, then deleted |
| Chat messages | LangGraph checkpoints, traces | Answer follow-ups, debug quality | 30 days; PII redacted in traces |
| Feedback comments | `feedback` | Improve answers | 180 days |

Synthetic dealers mean no real personal data during development. Use fake names and numbers in tests.

## Principles applied
- **Notice and consent:** consent text shown before lead capture; version and timestamp stored.
- **Purpose limitation:** leads used only by that dealer for that test ride.
- **Data minimisation:** only name and phone; no address, no ID numbers.
- **Erasure:** `DELETE /v1/leads/{id}` (operator) and a retention job.
- **Security:** encryption at rest, RLS, redaction in logs and traces.

## Open items
- [ ] Final consent wording
- [ ] Who is data fiduciary vs processor in a real dealer deployment (RideWise operator vs dealer)
