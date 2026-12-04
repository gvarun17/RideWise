# Runbook: Suspected tenant data leak (Sev 1)
1. Disable dealer mode for the affected tenants (feature flag or revoke API keys).
2. Capture evidence: request id, trace, query, rows returned.
3. Check: did the request run inside a tenant-scoped transaction? Is RLS enabled on the table? Is the app using the non-owner role? Did a cache or index bypass the DB?
4. Fix and add a regression test to the tenant-isolation suite (#42).
5. Re-run the full isolation suite; re-enable tenants.
6. Postmortem within 24 hours. In a real deployment, inform the affected clients.
