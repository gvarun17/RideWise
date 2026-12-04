# Skills Matrix

Each in-demand skill, where RideWise teaches it, and what to say about it in an interview. Phases link to the [learning path](learning-path.md); issue numbers are the GitHub issues.

| Skill | Role | Phase | Issues | Tools | Interview evidence |
|---|---|---|---|---|---|
| RAG fundamentals | AI Eng | 1 | 07–13 | pgvector, Claude | Built the loop end to end; can explain each failure mode |
| Golden datasets and RAG evals | AI Eng, MLOps | 2 | 14–16, 19 | Ragas, pytest | Baseline scorecard; metric definitions |
| LLM observability | AI Eng, MLOps | 2 | 17 | Langfuse, OpenTelemetry | Cost and latency per request |
| Experiment tracking | MLOps | 2 | 18 | MLflow | Every change logged with config + metrics |
| Chunking and embeddings | AI Eng | 3 | 20, 21 | sentence-transformers | Bake-off ADR |
| Hybrid search and reranking | AI Eng | 3 | 22, 23 | Postgres FTS, RRF, cross-encoder | Before/after recall table |
| Query understanding | AI Eng | 3 | 24, 25 | Claude structured output | Filter extraction accuracy |
| Parent-doc and contextual retrieval | AI Eng | 3 | 26, 27 | Custom | Measured effect |
| Agents | AI Eng, FDE | 4 | 29, 33, 34 | LangGraph | Router design and checkpointing |
| Tool calling and text-to-SQL | AI Eng, FDE | 4 | 30–32 | LangGraph, Postgres | Safe SQL design |
| MCP | AI Eng, FDE | 4 | 35 | MCP Python SDK | Working server used from a client |
| Agent evals | AI Eng | 4 | 36 | Custom harness | Tool-selection accuracy |
| Multimodal extraction | AI Eng, FDE | 5 | 37, 38 | Claude vision, Pydantic | Extraction accuracy + review queue |
| Multi-tenancy and data isolation | FDE, Platform | 5 | 39, 42 | Postgres RLS | Leakage tests enforced in DB |
| Client data connectors | FDE | 5 | 40, 41 | pandas, openpyxl | Onboarding time measured |
| Privacy and PII | FDE | 5 | 43 | Presidio or regex | DPDP-aware lead handling |
| Fine-tuning retrieval models | MLOps | 6 | 44–46 | sentence-transformers, PEFT/LoRA | Honest comparison vs baseline |
| Model registry | MLOps | 6 | 47 | MLflow Registry | Promotion workflow |
| ML pipelines | MLOps | 6 | 48, 51 | Prefect | Nightly pipeline with eval gate |
| CI eval gates | MLOps | 6 | 49 | GitHub Actions | Blocked PR example |
| Drift monitoring | MLOps | 6 | 50 | Custom + Grafana | Alerts on data and query drift |
| Containers and Kubernetes | Platform | 7 | 52, 53 | Docker, Helm, kind | Chart and local deploy |
| Infrastructure as code | Platform | 7 | 54 | Terraform, EKS | Reproducible stack + destroy |
| Secure CI/CD | Platform | 7 | 55 | GitHub OIDC | No long-lived keys |
| LLM gateway and fallback | AI Eng, MLOps | 7 | 56 | LiteLLM | Failover test |
| Model serving | MLOps | 7 | 57 | vLLM | Throughput and cost notes |
| Monitoring and SLOs | MLOps, Platform | 7 | 58 | Prometheus, Grafana | Dashboards and alerts |
| Guardrails | AI Eng | 7 | 59 | Guardrails AI or custom | Injection and price-check tests |
| Managed AI services | FDE, Cloud | 7 | 60 | Bedrock Knowledge Bases | Managed vs built ADR |
| Load and cost testing | MLOps | 7 | 61 | k6 or Locust | p95 and cost per 1k queries |
| Discovery, scoping, handover | FDE | 8 | 62–65 | Templates | Filled artifacts |
| Communicating results | FDE | 8 | 66, 67 | Demo, case study | Portfolio piece |
