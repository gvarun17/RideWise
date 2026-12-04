# ADR 0006: LiteLLM gateway with hosted primary and self-hosted fallback
**Status:** Accepted
**Context:** Need provider fallback, per-tenant budgets, one place for cost logging, and the option to route some calls to a self-hosted model.
**Decision:** All model calls go through a LiteLLM proxy from Phase 7. Primary: hosted Claude. Fallback: self-hosted open-weights model on vLLM (or Ollama locally). Final fallback: template answer built from retrieved data without model text.
**Alternatives:** Direct SDK calls with custom retry logic; managed gateways from cloud providers.
**Consequences:** Model changes are configuration, not code. Adds one service to run and monitor.
