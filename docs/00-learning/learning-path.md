# Learning Path: Phases, Goals, What I Learn, What I Build

**Status:** v1 · **Owner:** Varun

RideWise is built in 9 phases (0–8). Each phase has one goal, a set of skills it teaches, the concrete things it builds, and exit criteria that must be true before moving on. Each phase is a GitHub milestone; each issue belongs to exactly one phase.

Rule for every phase: **measure, change one thing, measure again, write it down** in `notes/phase-N.md`. Numbers you measured yourself are what make this project credible in interviews.

| Phase | Name | Weeks (planning) | Role it prepares for |
|---|---|---|---|
| 0 | Foundations and data | 1 | All |
| 1 | Naive RAG | 1 | AI Engineer |
| 2 | Evals and observability | 1 | AI Engineer, MLOps |
| 3 | Advanced RAG | 2 | AI Engineer |
| 4 | Agents, tools and MCP | 2 | AI Engineer, FDE |
| 5 | Multimodal ingestion and multi-tenant dealers | 2 | FDE |
| 6 | MLOps | 2 | MLOps |
| 7 | Production on Kubernetes | 2 | MLOps, Platform |
| 8 | FDE engagement and handover | 1 | FDE |

---

## Phase 0: Foundations and data
**Goal:** a working skeleton and a real, legally usable dataset, before any AI code.

**What I learn**
- Python project tooling for AI work: `uv`, `ruff`, `mypy`, `pytest`, Docker Compose
- Postgres 16 with the `pgvector` extension
- Data sourcing discipline: what you may use, recording licences, keeping raw data out of Git
- Data versioning with DVC

**What I build**
- Repo layout, local Postgres + pgvector, FastAPI `/healthz`, one passing test
- Bike catalogue CSV: about 40 models across 8 brands (specs + ex-showroom price per city)
- Document corpus: brochures, spec sheets, owner manuals for those models, each recorded in the [licence register](../04-security-compliance/data-licence-register.md)
- RTO, road-tax and insurance reference notes for Pune and Hyderabad
- Synthetic data for 3 fictional dealers (messy on purpose)
- DVC tracking the raw corpus with a private S3 remote

**Exit criteria**
- [ ] Fresh clone → README → `/healthz` and `pytest` pass with no undocumented steps
- [ ] 40 models in the catalogue; ≥ 80 documents in the corpus, all in the licence register
- [ ] `dvc pull` restores the corpus on a clean machine

---

## Phase 1: Naive RAG
**Goal:** the simplest end-to-end RAG system that answers spec questions with citations.

**What I learn**
- The RAG loop: load → chunk → embed → store → retrieve → prompt → answer
- Embeddings and cosine similarity; what top-k means
- Prompting for grounded answers with numbered citations
- Why naive RAG fails (wrong chunk, split tables, vague questions)

**What I build**
- PDF/HTML text extraction into one document schema
- Fixed-size chunking with overlap
- Embeddings stored in pgvector; vector search
- `POST /v1/chat` returning an answer plus citations
- Streamlit chat UI that shows the source snippets
- `notes/phase-1.md`: 10 questions it gets wrong and why

**Exit criteria**
- [ ] Asking "What is the fuel tank capacity of model X?" returns the right number with a citation to the right document
- [ ] The failure list exists; each failure is tagged (retrieval miss, chunking, generation, data gap)

---

## Phase 2: Evals and observability
**Goal:** measure quality and cost before improving anything.

**What I learn**
- Golden datasets: how to write them, cover categories, avoid leakage
- Retrieval metrics: recall@k, MRR, nDCG
- Generation metrics: faithfulness, answer relevancy, context precision (Ragas); LLM-as-judge and its biases
- LLM tracing: spans, token counts, cost per request (Langfuse, OpenTelemetry)
- Experiment tracking (MLflow)

**What I build**
- 100 golden questions in 5 categories (spec lookup, comparison, price/on-road, manual/maintenance, out-of-scope)
- Retrieval eval harness and Ragas generation evals; a `make eval` command
- Self-hosted Langfuse tracing every chat request
- MLflow logging config + metrics for every eval run
- Baseline numbers recorded in the [evaluation plan](../05-quality/evaluation-plan.md)

**Exit criteria**
- [ ] One command produces a scorecard (retrieval + generation + latency + cost)
- [ ] Baseline recorded; every later change is compared to it

---

## Phase 3: Advanced RAG
**Goal:** improve retrieval quality with measured, one-at-a-time changes.

**What I learn**
- Chunking strategies (fixed, recursive, semantic, structure-aware for spec tables)
- Choosing an embedding model with a bake-off (hosted vs self-hosted)
- Hybrid search: BM25/full-text + vectors fused with Reciprocal Rank Fusion
- Cross-encoder reranking
- Metadata filtering, query rewriting, multi-query expansion
- Parent-document retrieval and contextual retrieval (chunk-level context added before embedding)

**What I build**
- Each technique as a switchable config option, run through the eval harness, logged in MLflow
- ADR recording the embedding model choice
- `notes/phase-3.md` with a before/after table for every technique

**Exit criteria**
- [ ] recall@10 and faithfulness both improved over the Phase 2 baseline (target: recall@10 ≥ 0.90)
- [ ] Every technique kept or dropped based on its measured effect, not on opinion

---

## Phase 4: Agents, tools and MCP
**Goal:** answer multi-step questions that need calculation, SQL and comparison, not only document lookup.

**What I learn**
- Agent design with LangGraph: state, nodes, edges, routing, checkpoints
- Tool calling with structured inputs and outputs
- Text-to-SQL safely (read-only role, allow-listed tables, row limits)
- When to ask a clarifying question instead of guessing
- Model Context Protocol (MCP): building a server and exposing tools to any MCP client
- Agent evals: tool-selection accuracy and task success

**What I build**
- LangGraph router: RAG, SQL, calculators, compare, clarify
- Tools: on-road price, EMI, 5-year running cost, side-by-side comparison
- Session memory with a Postgres checkpointer
- RideWise MCP server (catalogue search, dealer inventory, calculators)
- 30 multi-step agent scenarios in the eval suite

**Exit criteria**
- [ ] "Compare X and Y on-road in Pune with 20% down over 3 years" returns a correct table with citations
- [ ] Tool-selection accuracy ≥ 90% on the scenario set
- [ ] MCP server works from an MCP client (Claude Desktop or MCP Inspector)

---

## Phase 5: Multimodal ingestion and multi-tenant dealers
**Goal:** onboard a dealer from messy raw files to an isolated, working instance in under an hour.

**What I learn**
- Vision models for document extraction into validated schemas
- Human-in-the-loop review for low-confidence extractions
- Multi-tenancy: tenant ids, Postgres row-level security, isolation testing
- Writing connectors for messy client data (Excel, PDFs, WhatsApp exports)
- PII handling and consent for leads (DPDP basics)

**What I build**
- Vision pipeline: brochure spec tables and offer-board photos → Pydantic rows with confidence
- Streamlit review queue
- Tenant model with RLS; cross-tenant leakage tests
- Dealer connectors and a one-command onboarding CLI
- Lead capture with consent and PII redaction in logs and traces

**Exit criteria**
- [ ] A new synthetic dealer goes from raw folder to working chat in < 60 minutes
- [ ] Cross-tenant tests return zero foreign rows, enforced by the database, not only by app code

---

## Phase 6: MLOps
**Goal:** treat models, data and indexes as versioned, tested, automatically deployed artifacts.

**What I learn**
- Fine-tuning retrieval models: embedding fine-tuning (sentence-transformers) and reranker fine-tuning with LoRA/PEFT
- Synthetic training data generation and proper train/test splits
- Model registry and promotion (MLflow)
- Orchestrated pipelines (Prefect): ingest → chunk → embed → index → eval
- CI eval gates; drift and freshness monitoring
- Blue/green index deployment

**What I build**
- Fine-tuned embedding model and reranker, compared against off-the-shelf
- Registered model versions with stages
- Nightly pipeline with eval at the end
- GitHub Actions gate that blocks merges when scores drop
- Drift checks (new models launched, price changes, query-topic shift) with alerts
- Index versioning with swap-only-if-evals-pass

**Exit criteria**
- [ ] A pull request that lowers recall@10 or faithfulness below threshold is blocked automatically
- [ ] Fine-tuning result documented honestly, including if it did not help

---

## Phase 7: Production on Kubernetes
**Goal:** run RideWise on Kubernetes in AWS with gateways, guardrails, dashboards and cost control.

**What I learn**
- Helm charts, kind locally, EKS in AWS (Terraform)
- GitHub Actions OIDC to AWS (no long-lived keys)
- LLM gateway pattern (LiteLLM): routing, fallback, per-tenant budgets
- Serving open-weights models with vLLM on GPU
- Prometheus, Grafana, OpenTelemetry; SLOs and alerts
- Input and output guardrails
- Managed vs self-built: Bedrock Knowledge Bases comparison
- Load testing and cost per 1,000 queries

**What I build**
- Production images, Helm chart, Terraform stack with a destroy script
- CD to a staging namespace
- LiteLLM gateway with hosted Claude primary and self-hosted fallback
- Time-boxed vLLM GPU deployment
- Dashboards and alerts; guardrails; load test report
- ADR comparing Bedrock Knowledge Bases with the self-built pipeline

**Exit criteria**
- [ ] Staging on EKS serves chat with p95 within the [SLO](../07-operations/observability-slo.md)
- [ ] Killing the hosted model provider falls back without user-visible errors
- [ ] `terraform destroy` leaves zero billable resources

---

## Phase 8: FDE engagement and handover
**Goal:** run a full simulated client engagement and turn the project into portfolio and interview material.

**What I learn**
- Discovery: asking about the problem, not the solution
- Scoping: success metrics, out-of-scope, risks
- Delivering against metrics and proving them with evals
- Handover: runbooks, training, support boundaries
- Telling the story: demo and case study

**What I build**
- Filled [discovery](../08-fde/discovery-template.md), [scope/SOW](../08-fde/scope-sow-template.md), [handover runbook](../08-fde/handover-runbook-template.md) and [case study](../08-fde/case-study-template.md) for "Dealer A"
- A 5-minute demo recording
- Interview pack: system design write-up, trade-off Q&A, résumé bullets

**Exit criteria**
- [ ] Case study shows measured before/after numbers
- [ ] Someone else could operate Dealer A's instance from the handover runbook alone
