# Evaluation Plan (Golden Sets and Gates)

The harness is built in Phase 2 under `eval/`. Thresholds below are planning values; replace them with real numbers after the baseline (issue #19). Thresholds only move up.

## Datasets (versioned)
| Set | Size | Content | Phase |
|---|---|---|---|
| `golden/core.jsonl` | 100 | 25 spec lookup, 20 comparison, 20 price/on-road, 20 manual/maintenance, 15 out-of-scope | 2 |
| `golden/agent.jsonl` | 30 | Multi-step tasks with expected tool sequence and final values | 4 |
| `golden/dealer.jsonl` | 30 (10 per dealer) | Dealer-mode questions incl. cross-tenant traps | 5 |
| `golden/adversarial.jsonl` | 30+ | Injection, tampering requests, off-topic, price-bait | 7 |
| `golden/ci_subset.jsonl` | 25 | Fast, stratified sample of core for PRs | 6 |

Each item: question, category, city/tenant, expected answer, expected chunk ids, must-include and must-not-include strings.

## Metrics and gates
| Layer | Metric | Baseline (Phase 2) | Gate |
|---|---|---|---|
| L1 Retrieval | recall@10, MRR, nDCG@10 | TBD | recall@10 ≥ 0.90 (Phase 3+) |
| L2 Grounding | Ragas faithfulness; uncited fact rate | TBD | faithfulness ≥ 0.90 |
| L3 Answer quality | Answer relevancy; LLM-judge rubric (calibrated on 30 human labels) | TBD | Set after baseline |
| L4 Price accuracy | Prices matching DB | TBD | 100% |
| L5 Agent | Tool-selection accuracy; task success | — | ≥ 90% / ≥ 85% |
| L6 Isolation | Cross-tenant rows returned | — | 0 |
| L7 Latency and cost | p95; tokens and ₹ per answer | TBD | Within SLO and budget |

## Process
Baseline (Phase 2) → every technique change runs the full core set and logs to MLflow (Phase 3) → CI subset on every PR, full suite nightly (Phase 6) → user feedback triaged weekly into new golden items.

## LLM-as-judge rules
- Judge model differs from (or is larger than) the answering model.
- Rubric with explicit scores; calibrate against 30 human-labelled answers and record agreement.
- Cache judge outputs by (question, answer) hash to save cost in CI.
