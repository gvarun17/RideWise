# Glossary

| Term | Meaning in RideWise |
|---|---|
| **RAG** | Retrieval-Augmented Generation: find relevant text first, then have the model answer only from it |
| **Chunk** | A piece of a document (for example 500 tokens) that is embedded and retrieved on its own |
| **Embedding** | A list of numbers representing meaning; similar texts get nearby vectors |
| **pgvector** | Postgres extension that stores vectors and finds nearest neighbours |
| **HNSW** | The approximate nearest-neighbour index type used by pgvector |
| **BM25 / full-text** | Keyword-based ranking; good for model names and numbers |
| **Hybrid search** | Running vector and keyword search together and merging results |
| **RRF** | Reciprocal Rank Fusion: merges ranked lists using positions, not raw scores |
| **Reranker / cross-encoder** | A model that scores (question, chunk) pairs together; slower but more accurate than embeddings |
| **Parent-document retrieval** | Retrieve small chunks for precision, send the larger section they belong to for context |
| **Contextual retrieval** | Prepend a short, document-aware summary to each chunk before embedding it |
| **Query rewriting** | Turning a vague question into one or more better search queries |
| **Golden set** | Hand-checked questions with known answers and source chunks, used for evals |
| **recall@k** | Share of questions where a correct chunk appears in the top k results |
| **MRR** | Mean Reciprocal Rank: rewards putting the correct chunk near the top |
| **nDCG** | Ranking quality metric that rewards relevant results higher in the list |
| **Faithfulness** | Whether every claim in the answer is supported by the retrieved context |
| **LLM-as-judge** | Using a model to grade answers against a rubric; needs calibration against human labels |
| **Agent** | An LLM loop that decides which tool to call next based on state |
| **LangGraph** | Library for building agents as state graphs with nodes, edges and checkpoints |
| **Tool calling** | The model returns a structured request to run a function; the app runs it and returns the result |
| **MCP** | Model Context Protocol: a standard way to expose tools and data to any compatible AI client |
| **Tenant** | One dealer; all their data is isolated from other dealers |
| **RLS** | Postgres row-level security: the database itself filters rows by tenant |
| **LoRA / PEFT** | Parameter-efficient fine-tuning: train small adapter weights instead of the whole model |
| **Model registry** | A catalogue of model versions with stages (staging, production) |
| **Drift** | When incoming data or questions change so the system's quality drops |
| **Eval gate** | A CI check that fails a pull request when eval scores drop below thresholds |
| **LLM gateway** | A proxy (LiteLLM) in front of model providers for routing, fallback, budgets and logging |
| **vLLM** | A high-throughput server for open-weights LLMs |
| **On-road price** | Ex-showroom price + road tax + registration + insurance + other charges |
| **FDE** | Forward Deployed Engineer: an engineer who builds and deploys inside a client's environment and data |
| **SOW** | Statement of Work: the agreed scope, deliverables and success metrics |
| **DPDP** | India's Digital Personal Data Protection Act, 2023 |
