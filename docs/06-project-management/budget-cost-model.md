# Budget and Cost Model

**Status:** Structure only. Fill real prices from provider pricing pages on the day you set the budget; they change.

## Monthly ceilings (decide and set alerts)
| Item | Ceiling (₹/month) | Alert at | Where set |
|---|---|---|---|
| Hosted LLM API (answers, judge, vision, contextual retrieval) | | 50%, 80% | Provider console + LiteLLM budgets |
| AWS (EKS, RDS, NAT, S3, ECR, GPU sessions) | | 50%, 80% | AWS Budgets |
| Other (domain, misc.) | | | |

## Cost drivers and levers
| Driver | Lever |
|---|---|
| Contextual retrieval (one model call per chunk at ingestion) | Cheap model, prompt caching, run once per content hash |
| Ragas and LLM-judge evals | CI subset of 25; cache by hash; full suite nightly only |
| EKS control plane + nodes | Bring up only for sessions; destroy after |
| NAT gateway | Single NAT or VPC endpoints; destroy with the stack |
| GPU node for vLLM | 2-hour sessions; scale to zero |
| RDS | Smallest class; stop when not in use, or use in-cluster Postgres for short sessions |

## Unit economics to measure
- ₹ per answer (hosted vs self-hosted) — from Langfuse / LiteLLM
- ₹ per dealer onboarding (vision + embeddings)
- ₹ per full eval run
Record them in `notes/phase-2.md` and `notes/phase-7.md`.
