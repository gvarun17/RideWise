# Runbook: Re-index failed
1. The live index is unaffected (new versions build as `candidate`). Confirm in `index_versions`.
2. Open the Prefect flow run; find the failed task (extract, embed, write, eval).
3. Common causes: embedding API rate limit (retry with backoff), malformed document (quarantine it and continue), DB disk or connection limits.
4. Re-run the flow from the failed task. Delete partial candidate rows if the version is abandoned.
