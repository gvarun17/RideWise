# Risk Register and Open Decisions

| ID | Risk | L | I | Mitigation | Owner |
|---|---|---|---|---|---|
| R1 | Corpus too thin or hard to extract (scanned PDFs, image tables) | M | H | Start with 40 models; vision extraction in Phase 5; record gaps | Varun |
| R2 | Licence or site-terms problem with documents | M | H | [Licence register](../04-security-compliance/data-licence-register.md); private DVC remote; no scraping | Varun |
| R3 | Prices go stale, answers mislead | H | M | Show "prices as of" date; freshness checks (#50) | Varun |
| R4 | Cloud bill shock (EKS, NAT, GPU) | M | H | Time-boxed sessions, destroy scripts, AWS Budgets alerts | Varun |
| R5 | LLM token cost from evals in CI | M | M | Small CI subset, judge caching, cheap model for routing | Varun |
| R6 | Scope creep: polishing features instead of learning goals | H | M | Phase exit criteria; MVP = Phase 4 | Varun |
| R7 | Fine-tuning shows no gain | M | L | Fine; document honestly; the process is the learning | Varun |
| R8 | Tool/library churn (LangGraph, Ragas, MCP SDK APIs change) | M | M | Pin versions in `uv.lock`; wrap libraries behind small interfaces | Varun |
| R9 | Time competes with certification prep and job search | H | M | Small issues (≤ 1 day); shortest path documented in the plan | Varun |

## Open decisions
- [ ] Embedding model (issue #21 → ADR 0009)
- [ ] Monthly ceilings: LLM API, AWS (set in [budget model](budget-cost-model.md))
- [x] Which 8 brands and 40 models (issue #02): Honda, Hero, TVS, Bajaj, Royal Enfield, Yamaha, Suzuki, Ather; list in `data/seed/catalogue.csv`
- [ ] Self-hosted model for fallback (size that fits one GPU and gives acceptable answers)
- [ ] Managed vs self-built RAG conclusion (issue #60 → ADR 0010)
