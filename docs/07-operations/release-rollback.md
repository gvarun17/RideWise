# Release and Rollback

## Application
- Images tagged with the Git SHA; Helm release history kept (`--history-max 10`).
- Rollback: `helm rollback ridewise <revision> -n ridewise-staging`; verify `/readyz` and the smoke eval.

## Prompts
- Prompts are versioned files; the version is logged on every trace. Rollback = revert the file and redeploy.

## Index versions
- New index built as `candidate`, evaluated, promoted to `live` only if it meets or beats the current one ([ADR 0008](../03-technical/adr/0008-evals-gate-merges.md)).
- Rollback: set the previous version back to `live` (one SQL update or `ridewise index promote <id>`). See [runbook](runbooks/retrieval-quality-drop.md).

## Models (embedder, reranker)
- Promoted through MLflow Registry stages. Rollback = transition the previous version back to Production and redeploy. Embedder rollback also requires the matching index version.

## Database
- Alembic migrations are expand/contract so the previous app version still works after a migration.
