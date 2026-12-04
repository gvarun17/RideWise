# Definition of Done

An issue is done when:
- [ ] Its acceptance criteria pass
- [ ] Unit/integration tests added and green; lint (`ruff`) and types (`mypy`) clean
- [ ] If it touches retrieval, prompts, models or data: eval run logged in MLflow and compared to the previous run
- [ ] No eval gate regressed (from Phase 6, enforced by CI)
- [ ] No secrets, raw licensed documents or personal data committed
- [ ] Telemetry added where relevant (traces/metrics/logs) with PII redacted
- [ ] Docs updated (API spec, ADR if a decision was made, runbook if operational)
- [ ] Merged into `dev` via PR that links the issue and shows evidence (test output, eval numbers, screenshots)

A phase is done when its exit criteria in the [learning path](../00-learning/learning-path.md) are met and `notes/phase-N.md` is written.
