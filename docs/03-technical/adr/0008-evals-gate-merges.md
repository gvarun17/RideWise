# ADR 0008: Eval scores gate merges and index promotion
**Status:** Accepted
**Context:** Prompt, chunking and model changes can silently lower quality. Opinions about "better answers" are unreliable.
**Decision:** CI runs the fast eval subset on every PR and fails below thresholds in the [evaluation plan](../../05-quality/evaluation-plan.md). Nightly pipelines run the full suite. A new index version becomes live only if it beats or matches the current one.
**Alternatives:** Manual spot checks; evals only before releases.
**Consequences:** PRs cost some LLM tokens (keep the CI subset small, cache judge results). Thresholds start from the Phase 2 baseline and only move up.
