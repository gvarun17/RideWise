# Architecture Decision Records

ADRs are never rewritten. A changed decision gets a new ADR that supersedes the old one. Template: Status, Context, Decision, Alternatives, Consequences.

| ADR | Decision | Status |
|---|---|---|
| [0001](0001-rag-for-facts-finetune-retrieval-only.md) | RAG for facts; fine-tune only retrieval models, not the LLM | Accepted |
| [0002](0002-postgres-pgvector.md) | One Postgres with pgvector for structured data, vectors and full-text | Accepted |
| [0003](0003-langgraph-agent.md) | LangGraph for agent orchestration | Accepted |
| [0004](0004-permitted-data-only.md) | Permitted data only; no scraping; raw files outside Git | Accepted; hand-download part superseded by 0011 |
| [0005](0005-tenant-isolation-rls.md) | Tenant isolation with Postgres row-level security | Accepted |
| [0006](0006-litellm-gateway.md) | LiteLLM gateway with hosted primary and self-hosted fallback | Accepted |
| [0007](0007-kind-local-eks-time-boxed.md) | kind locally; EKS only in time-boxed sessions | Accepted |
| [0008](0008-evals-gate-merges.md) | Eval scores gate merges and index promotion | Accepted |
| 0009 | Embedding model choice | Pending (issue #21) |
| 0010 | Managed (Bedrock Knowledge Bases) vs self-built RAG | Pending (issue #60) |
| [0011](0011-scripted-download-of-listed-pdfs.md) | Scripted download of manifest-listed official PDFs (no crawling) | Accepted |
