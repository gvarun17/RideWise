# ADR 0002: One Postgres with pgvector
**Status:** Accepted
**Context:** Need structured data (models, prices, inventory), vectors, full-text search, tenant isolation and agent checkpoints. Solo developer; low cost.
**Decision:** Postgres 16 with pgvector for vectors (HNSW), `tsvector` for full-text, RLS for tenancy, and the LangGraph Postgres checkpointer.
**Alternatives:** Dedicated vector DB (Qdrant, Pinecone, OpenSearch). Better at very large scale, but adds a second store, sync logic and cost; RLS-style isolation is harder.
**Consequences:** One backup, one migration tool, joins between vectors and prices in one query. If scale or features demand it later, a dedicated vector DB can be compared in a spike.
