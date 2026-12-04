# Test Strategy

| Level | What | Tools | When |
|---|---|---|---|
| Unit | Chunkers, extractors, calculators (on-road, EMI, running cost), RRF, validators | pytest | Every PR |
| Integration | Postgres + pgvector queries, RLS policies, API endpoints, agent graph with a stub model | pytest + Docker Compose (testcontainers optional) | Every PR |
| Contract | OpenAPI matches implementation; MCP tool schemas | schemathesis (optional), MCP Inspector | Every PR / manual |
| Evaluation | Retrieval, generation, agent, price check, adversarial | Eval harness, Ragas | CI subset per PR; full nightly |
| Load | Chat p95, throughput, cost per 1k | k6 or Locust | Phase 7 |
| Security | Secret scan, dependency scan, image scan, IaC scan | gitleaks, pip-audit, Trivy, tfsec/checkov | Every PR from Phase 7 |
| Drills | Provider outage fallback, index rollback, DB restore | Runbooks | Phase 7 |

## Rules
- Calculators are pure functions with table-driven tests (known inputs → known rupee outputs).
- LLM calls are stubbed in unit and integration tests; only eval tests call real models.
- Every bug found by an eval becomes a golden question.
- Tests never use real personal data.
