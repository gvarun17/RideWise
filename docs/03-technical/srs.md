# Software Requirements Specification (SRS)

Functional requirements are in the [PRD](../01-product/prd.md). This file holds the measurable non-functional requirements. Targets are planning values until measured in Phase 2.

| ID | Area | Requirement | Verified by |
|---|---|---|---|
| N1 | Latency | Chat p95 ≤ 6 s end to end; first streamed token p95 ≤ 2 s | Load test (#61), Grafana |
| N2 | Retrieval | recall@10 ≥ 0.90 on the golden set | Eval harness (#15) |
| N3 | Grounding | Faithfulness ≥ 0.90; 0 prices that don't match source | Ragas (#16), price check (#59) |
| N4 | Isolation | 0 cross-tenant rows returned, enforced by Postgres RLS | Tenant tests (#42) |
| N5 | Availability | Staging target 99.5% monthly (learning project, single region) | SLO dashboard (#58) |
| N6 | Resilience | Hosted LLM outage → automatic fallback to self-hosted or template answer | Failover test (#56) |
| N7 | Cost | Cost per answer tracked per tenant; monthly budget alert | Langfuse (#17), LiteLLM budgets (#56) |
| N8 | Privacy | No phone numbers or names in logs or traces | Redaction tests (#43) |
| N9 | Reproducibility | Corpus, eval set and models versioned; any eval re-runnable from a commit | DVC (#06), MLflow (#18, #47) |
| N10 | Security | No long-lived cloud keys in CI; secrets in AWS Secrets Manager | OIDC (#55) |
| N11 | Freshness | Price data older than 90 days is labelled stale in answers | Drift checks (#50) |
| N12 | Teardown | `terraform destroy` removes all billable resources | Phase 7 exit check |

## Constraints
- Solo developer on a Mac; must run fully local (Docker, Ollama) except hosted LLM calls.
- Cloud spend kept low: EKS and GPU only in short, time-boxed windows.
- Permitted data only ([licence register](../04-security-compliance/data-licence-register.md)).
