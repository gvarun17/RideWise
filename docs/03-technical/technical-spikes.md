# Technical Spikes

Time-boxed experiments. Each records a question, a method, the result, and the decision (ADR if it changes architecture).

| Spike | Question | Method | Time box | Issue | Result |
|---|---|---|---|---|---|
| S1 Chunking | Which chunking strategy gives the best recall@10 on spec tables and manuals? | Fixed, recursive, semantic, spec-table; same embedder; golden set | 1 day | #20 | Pending |
| S2 Embedding bake-off | Hosted vs self-hosted embeddings: quality, latency, cost | 3–4 models on the golden set | 1 day | #21 | Pending |
| S3 Vision extraction | How accurate is vision extraction of spec tables and offer boards? | 30 images, hand-labelled, field-level accuracy | 1 day | #37 | Pending |
| S4 vLLM serving | Throughput and cost of a self-hosted 7–8B model on one GPU | vLLM on EKS GPU node, k6 load | 2 hours GPU | #57 | Pending |
| S5 Managed RAG | Bedrock Knowledge Bases vs self-built on the same dealer | Same golden subset, compare quality, cost, control | 1 day | #60 | Pending |
| S6 Fine-tuned retrieval | Does fine-tuning the embedder/reranker beat off-the-shelf on held-out questions? | Train on synthetic pairs, test on held-out golden | 2 days | #45, #46 | Pending |

## Result template
```
## S<n> <name>
Question:
Setup (data, models, config, commit):
Results (table):
Decision:
What surprised me:
```
