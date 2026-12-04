# Component Design (Low-Level)

## C2 Ingestion
- `Document` model: `id, source_type (brochure|spec|manual|rto|dealer_doc|review), model_id?, tenant_id?, title, url_or_path, licence_id, page_count, fetched_at`.
- Extractors: `pdf` (pymupdf, keeps page numbers), `html` (trafilatura or BeautifulSoup), `vision` (Claude, returns Pydantic rows + confidence), `excel` (openpyxl/pandas), `whatsapp` (text export parser).
- Chunkers (switchable by config): `fixed(size, overlap)`, `recursive`, `semantic`, `spec_table` (one chunk per table section). Each chunk keeps `document_id, page, section, parent_id`.
- Contextualizer (Phase 3): prepends a 1–2 sentence, model-written context to each chunk before embedding; cached by chunk hash.
- Embedder interface: `embed(texts) -> list[vector]`; implementations: hosted API, local sentence-transformers. Model name and version stored on each row.
- Idempotent upsert keyed by content hash.

## C4 Retrieval
- `search(query, filters, k, tenant_id) -> list[ScoredChunk]`
- Branches: vector (pgvector HNSW, cosine), lexical (Postgres `tsvector` + `ts_rank_cd`, plus trigram on model names).
- Fusion: RRF with configurable `k` (default 60).
- Rerank: cross-encoder on top 30 → top 8.
- Filters: brand, segment, fuel, price band, city, tenant; extracted from the question by a structured-output call.
- Query rewriting: optional multi-query (3 variants), results fused.
- Parent-document: return parent section text for the top chunks, deduplicated.

## C5 Agent (LangGraph)
- State: `messages, tenant_id, city, budget, filters, retrieved, tool_results, needs_clarification`.
- Nodes: `guard_in → understand → route → {rag | sql | calc | compare | clarify} → compose → guard_out`.
- Tools: `search_docs`, `query_catalogue` (read-only SQL, allow-listed views, LIMIT 50), `on_road_price(model_id, city)`, `emi(principal, rate, months)`, `running_cost(model_id, km_per_day, years, city)`, `compare_models(ids)`.
- Checkpointer: Postgres (`langgraph-checkpoint-postgres`), keyed by session id.
- Prompts versioned in `agent/prompts/` with a version string logged on every trace.

## C6 API
See [OpenAPI](api-spec/openapi.yaml). SSE for chat. Request id on every response; consistent error body `{error: {code, message, request_id}}`.

## C8 MCP server
- Transport: stdio for local clients, streamable HTTP for remote.
- Tools mirror agent tools; resources: `catalogue://models`, `dealer://{slug}/inventory` (requires dealer key).

## C9 Tenancy
- `dealers(id, slug, name, city, api_key_hash, created_at)`.
- Every tenant-owned table has `tenant_id`; RLS policy `tenant_id = current_setting('app.tenant_id')::uuid`. Public catalogue rows have `tenant_id IS NULL` and are readable by all.
- API sets `app.tenant_id` per transaction from the resolved key.

## C14 Evaluation
- `eval/golden/*.jsonl`: `{id, category, question, city?, tenant?, expected_answer, expected_chunk_ids, must_include, must_not_include}`.
- Harnesses: `retrieval.py` (recall@k, MRR, nDCG), `generation.py` (Ragas), `agent.py` (tool sequence match, task success), `price_check.py`.
- Output: JSON scorecard + MLflow run.
