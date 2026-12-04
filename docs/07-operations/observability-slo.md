# Observability and SLOs

## Signals
| Signal | Tool | Examples |
|---|---|---|
| LLM traces | Langfuse | Spans per node (guard, retrieve, rerank, tools, generate), tokens, cost, prompt version, tenant |
| Metrics | Prometheus + Grafana | Request rate, errors, latency, first-token latency, retrieval latency, fallback count, tokens/min, cost/hour per tenant |
| Logs | Structured JSON (stdout) | request_id, tenant, route, status; no PII |
| Traces (non-LLM) | OpenTelemetry | API → DB → gateway |
| Quality | Nightly eval scores pushed as metrics | recall@10, faithfulness, price accuracy over time |

## SLOs (staging, planning values)
| SLO | Target | Alert |
|---|---|---|
| Availability (non-5xx) | 99.5% / 30 days | Burn rate > 2× over 1 h |
| Chat latency p95 | ≤ 6 s | p95 > 6 s for 15 min |
| First token p95 | ≤ 2 s | p95 > 2 s for 15 min |
| Nightly recall@10 | ≥ gate | Any drop below gate |
| Fallback rate | < 5% | > 5% for 15 min |
| LLM spend | Within daily budget | 80% of daily budget |

## Dashboards
1. Service overview (RED metrics)
2. LLM: tokens, cost, latency by model and tenant, fallback rate
3. Retrieval: latency per stage, empty-result rate
4. Quality: eval scores over time, feedback ratings
