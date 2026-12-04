# Runbook: Retrieval quality drop
1. Open the nightly scorecard and MLflow: which metric dropped, from which run, which categories.
2. Check what changed since the last good run: index version, embedder version, chunker config, prompt version, new documents.
3. Mitigate: promote the previous `live` index version (`ridewise index promote <id>`) and/or roll back the model in MLflow Registry.
4. Investigate failing questions in Langfuse traces: retrieval miss, rerank error, or generation error.
5. Fix, re-run full eval, promote only if it meets the gate. Add any new failure as a golden question.
