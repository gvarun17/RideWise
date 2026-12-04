# Runbook: Hosted LLM provider outage or heavy errors
1. Confirm on the provider status page and the LLM dashboard (error rate, fallback count).
2. Expected behaviour: LiteLLM retries with jitter, then routes to the self-hosted model; if that is unavailable, the API returns template cards (retrieved facts without model text).
3. If prolonged: show a banner "Answers may be shorter right now"; pause nightly evals and contextual-retrieval jobs to save quota.
4. After recovery: confirm error rate is normal; check spend for retry storms; note the incident in `notes/postmortems/` if Sev 2.
