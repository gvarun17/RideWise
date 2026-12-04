# Integration Specs

| Integration | Used for | Interface | Failure handling | Phase |
|---|---|---|---|---|
| Anthropic Claude (hosted) | Answers, filter extraction, vision extraction, contextual retrieval, LLM-as-judge | Via LiteLLM gateway (from Phase 7; direct SDK before) | Retry with jitter → fallback model → template answer | 1+ |
| Embedding model (hosted or self-hosted) | Chunk and query embeddings | `Embedder` interface | Queue and retry; ingestion idempotent | 1, 3 |
| Cross-encoder reranker | Reranking | Local sentence-transformers | Skip rerank, log degraded mode | 3 |
| Ollama | Local open-weights model for dev and offline tests | OpenAI-compatible API | Dev only | 1+ |
| vLLM | Self-hosted fallback model in K8s | OpenAI-compatible API behind LiteLLM | Scale to zero when idle | 7 |
| Langfuse (self-hosted) | LLM traces, cost, prompt versions | SDK + OpenTelemetry | Tracing failures never fail a request | 2 |
| MLflow | Experiments, model registry | Tracking server | Eval still writes JSON scorecard locally | 2, 6 |
| DVC + S3 | Raw corpus and dealer files | `dvc push/pull` | Local cache | 0 |
| Prefect | Pipelines | Flows and deployments | Retries per task; alert on failure | 6 |
| AWS Bedrock Knowledge Bases | Managed RAG comparison (one dealer) | AWS SDK | Comparison only, not in the main path | 7 |
| MCP clients | Tool access for developers | MCP (stdio, streamable HTTP) | Tool errors returned as structured MCP errors | 4 |

## Model usage rules
- Use a small, fast Claude model for filter extraction and routing; a larger one for final answers and judging. Exact model ids live in config, never in code.
- Prompt caching on for the system prompt and tool definitions.
- Every model call logs: prompt version, model id, input/output tokens, latency, cost, tenant.
