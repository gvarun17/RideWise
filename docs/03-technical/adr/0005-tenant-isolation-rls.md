# ADR 0005: Tenant isolation with Postgres row-level security
**Status:** Accepted
**Context:** Dealers are separate clients. A bug in app code must not leak one dealer's prices, offers or leads to another, including through vector search.
**Decision:** Shared schema with `tenant_id` on tenant-owned rows; RLS policies enforce isolation; the API sets `app.tenant_id` per transaction; the app connects as a non-owner role so RLS always applies. Kubernetes namespaces per dealer are optional in Phase 7 for compute isolation.
**Alternatives:** Database per tenant (strongest, heavy to operate); schema per tenant (migrations multiply); app-level filtering only (one missed WHERE clause leaks data).
**Consequences:** Isolation is enforced by the database and tested (issue #42). Every query path, including vector search, must run inside a tenant-scoped transaction.
