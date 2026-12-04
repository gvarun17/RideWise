# ADR 0001: RAG for facts; fine-tune only retrieval models
**Status:** Accepted
**Context:** Prices, offers and stock change often; answers must show correct, cited facts. The project should also teach fine-tuning, a common MLOps interview topic.
**Decision:** Facts always come from retrieval or SQL at query time. The LLM is not fine-tuned. Fine-tuning is applied to the embedding model and the reranker (Phase 6), where it can be measured with retrieval metrics.
**Alternatives:** Fine-tune the LLM on bike data (stale immediately, can still invent prices, expensive to refresh, hard to cite).
**Consequences:** Updates are instant. Quality depends on retrieval, so retrieval is evaluated separately from generation. Fine-tuning results are judged on held-out golden questions.
