# Runbooks

| Runbook | Trigger |
|---|---|
| [LLM provider outage](llm-provider-outage.md) | Error rate on model calls, fallback rate alert |
| [Retrieval quality drop](retrieval-quality-drop.md) | Nightly eval below gate, feedback spike |
| [Suspected tenant data leak](tenant-data-leak-suspected.md) | Any report or test showing another dealer's data |
| [Re-index failed](reindex-failed.md) | Prefect flow failure, candidate index incomplete |
| [GPU node unavailable](gpu-node-unavailable.md) | vLLM pod pending, no GPU capacity |
