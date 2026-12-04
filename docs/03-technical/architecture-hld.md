# Architecture (High-Level Design)

Described in text and tables. Components are numbered C1–C16; GitHub issues carry a matching `component:` label.

## Request path (buyer chat)
1. **UI (C7)** sends the message to **API (C6)** `POST /v1/chat` with a session id and, in dealer mode, a tenant key.
2. **API** resolves the tenant (C9), opens a trace (C12) and calls the **agent (C5)**.
3. **Agent** (LangGraph) runs input guardrails (C13), then routes:
   - document question → **retrieval (C4)** → grounded answer
   - price, spec filter, inventory → **SQL tool** over the catalogue and dealer tables (C3)
   - money → **calculator tools** (on-road, EMI, running cost)
   - "compare" → comparison tool
   - under-specified → clarifying question
4. Model calls go through the **LLM gateway** (LiteLLM, C10) → hosted Claude, or self-hosted model as fallback.
5. Output guardrails (C13) check citations exist and every price matches the database; the answer streams back over SSE.

## Data path (ingestion)
1. **Data sources (C1):** catalogue CSV, brochures, spec sheets, manuals, RTO notes, dealer raw files. Raw files tracked by DVC, not Git.
2. **Ingestion (C2):** extract text (PDF/HTML), vision extraction for tables and photos, validate with Pydantic, chunk, add context, embed.
3. **Data store (C3):** Postgres 16 + pgvector: structured tables, chunks with embeddings, full-text index, tenant ids with RLS.
4. **Pipelines (C15):** Prefect flow runs ingest → index → eval nightly; a new index version is promoted only if evals pass.

## Components
| Id | Component | Responsibility | Main tech | Phase |
|---|---|---|---|---|
| C1 | Data sources | Catalogue, corpus, RTO notes, synthetic dealers | CSV, PDFs, DVC | 0 |
| C2 | Ingestion | Extract, validate, chunk, contextualize, embed | pypdf/pymupdf, Pydantic, Claude vision | 1, 3, 5 |
| C3 | Data store | Tables, vectors, FTS, RLS, checkpoints | Postgres 16, pgvector, Alembic | 0–5 |
| C4 | Retrieval | Vector + BM25, RRF, rerank, filters, rewriting, parent-doc | pgvector, Postgres FTS, cross-encoder | 1, 3 |
| C5 | Agent | Routing, tools, memory, clarifying | LangGraph, Claude | 4 |
| C6 | API | Chat (SSE), models, dealers, leads, health | FastAPI | 1–5 |
| C7 | UI | Buyer chat, dealer mode, review queue | Streamlit | 1, 5 |
| C8 | MCP server | Tools for MCP clients | MCP Python SDK | 4 |
| C9 | Tenancy | Dealers, connectors, onboarding CLI | Python, RLS | 5 |
| C10 | Infrastructure | Containers, K8s, AWS, gateway, model serving | Docker, Helm, kind, Terraform, EKS, LiteLLM, vLLM | 7 |
| C11 | CI/CD | Lint, test, eval gates, scans, deploy | GitHub Actions, OIDC | 2, 6, 7 |
| C12 | Observability | LLM traces, metrics, dashboards, alerts | Langfuse, OpenTelemetry, Prometheus, Grafana | 2, 7 |
| C13 | Security and guardrails | Input/output checks, PII, secrets | Custom validators, Presidio, Secrets Manager | 5, 7 |
| C14 | Evaluation | Golden sets, retrieval/generation/agent evals | pytest, Ragas, custom | 2–6 |
| C15 | MLOps | Experiments, registry, fine-tuning, pipelines, drift | MLflow, DVC, Prefect, sentence-transformers, PEFT | 2, 6 |
| C16 | FDE | Discovery, scope, handover, case study | Docs in `docs/08-fde` | 8 |

## Key decisions
See [ADRs](adr/README.md). Most important: RAG for facts, fine-tuning only retrieval models ([0001](adr/0001-rag-for-facts-finetune-retrieval-only.md)); one Postgres for everything ([0002](adr/0002-postgres-pgvector.md)); tenant isolation in the database ([0005](adr/0005-tenant-isolation-rls.md)); evals gate merges ([0008](adr/0008-evals-gate-merges.md)).

## Repository layout (code)
```
api/          FastAPI app
ingest/       extractors, chunkers, embedders, connectors
retrieval/    search, fusion, rerank, filters
agent/        LangGraph graph, tools, prompts
mcp_server/   MCP server
ui/           Streamlit app
eval/         golden sets, harnesses, reports
pipelines/    Prefect flows
training/     fine-tuning scripts
infra/        docker, helm, terraform
data/         DVC-tracked raw and processed data (not in Git)
notes/        phase write-ups
tests/        unit and integration tests
```
