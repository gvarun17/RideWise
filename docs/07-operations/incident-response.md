# Incident Response

Solo project, but practise the process; it is a common FDE and SRE interview topic.

## Severity
| Sev | Example | Response |
|---|---|---|
| 1 | Cross-tenant data shown; PII in logs | Stop the service for that tenant; fix; write postmortem |
| 2 | Chat down or all answers failing; wrong prices shown | Fix within the session; postmortem |
| 3 | Degraded quality, slow responses, fallback active | Fix within a day |

## Steps
1. Detect (alert, eval drop, user report).
2. Triage: severity, scope (which tenants), start time.
3. Mitigate first: rollback, fallback, disable a tenant, promote previous index.
4. Fix the cause.
5. Postmortem in `notes/postmortems/YYYY-MM-DD-title.md`: timeline, impact, root cause, what went well, action items (each an issue).

## Runbooks
See [runbooks](runbooks/README.md).
