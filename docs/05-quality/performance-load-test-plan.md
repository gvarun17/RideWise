# Performance and Load Test Plan

**When:** Phase 7 (issue #61), on staging (EKS) and once locally for comparison.

## Scenarios
| Scenario | Mix | Target |
|---|---|---|
| Steady | 5 concurrent users, 70% simple spec, 20% comparison, 10% on-road | p95 ≤ 6 s, error rate < 1% |
| Spike | Ramp 1 → 20 users over 2 min | No 5xx; HPA scales the API |
| Provider failure | Steady load while blocking the hosted LLM | Fallback answers, no 5xx |

## Measure
p50/p95/p99 latency, first-token latency, tokens per answer, ₹ per 1,000 answers (hosted vs self-hosted), DB CPU, pod CPU/memory.

## Tools
k6 (preferred) or Locust; Grafana for server metrics; Langfuse for token cost.

## Output
`notes/phase-7-load-test.md` with results table and the cost-per-1k comparison.
