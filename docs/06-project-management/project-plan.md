# Project Plan and Milestones

One GitHub milestone per phase. Estimates assume one developer working part-time alongside certification prep; re-estimate after Phase 1.

| Milestone | Target (from start) | Depends on | Done when |
|---|---|---|---|
| Phase 0: Foundations and data | Week 1 | Mac setup | Skeleton from clean clone; catalogue + corpus + licence register; DVC pull works |
| Phase 1: Naive RAG | Week 2 | Phase 0 | Cited answers to spec questions; failure list written |
| Phase 2: Evals and observability | Week 3 | Phase 1 | One-command scorecard; Langfuse traces; baseline recorded |
| Phase 3: Advanced RAG | Week 5 | Phase 2 | recall@10 and faithfulness above baseline; embedding ADR |
| Phase 4: Agents, tools and MCP | Week 7 | Phase 3 | Multi-step questions; MCP server; agent evals ≥ 90% |
| Phase 5: Multimodal + multi-tenant | Week 9 | Phase 4 | Dealer onboarded in < 60 min; zero leakage |
| Phase 6: MLOps | Week 11 | Phase 5 | Fine-tuning compared; registry; nightly pipeline; CI gate blocks regressions |
| Phase 7: Production on Kubernetes | Week 13 | Phase 6 | EKS staging with fallback, dashboards, guardrails, load test, clean teardown |
| Phase 8: FDE engagement | Week 14 | Phase 7 | Dealer A case study, demo, interview pack |

## Working rhythm
- One issue at a time on a `feature/NN-name` branch; PR into `dev`.
- End of each phase: write `notes/phase-N.md`, update the [skills matrix](../00-learning/skills-matrix.md) "interview evidence" with real numbers.
- If interview prep is urgent, the shortest useful path is Phases 0–4 (the MVP) plus #49 (CI eval gate) and #66 (demo).
