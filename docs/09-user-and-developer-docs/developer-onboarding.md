# Developer Onboarding

**Status:** Target setup. Commands become real as issues are completed; issue 1 creates the skeleton.

## Prerequisites (Mac)
- Docker Desktop
- Git and access to the repo
- `uv` (`brew install uv`); it installs Python 3.12
- Ollama (`brew install ollama`) for local models (from Phase 1)
- AWS CLI, Terraform, kubectl, Helm, kind (from Phase 7)
- An Anthropic API key (from Phase 1)

## Setup
```bash
git clone https://github.com/gvarun17/RideWise.git && cd RideWise
git checkout dev
cp .env.example .env          # fill in keys
docker compose up -d          # Postgres + pgvector (Langfuse and MLflow added in Phase 2)
uv sync
uv run alembic upgrade head   # from Phase 1
dvc pull                      # raw corpus, needs access to the private remote (Phase 0, #06)
```

## Run
```bash
uv run uvicorn api.main:app --reload          # API on :8000
uv run streamlit run ui/app.py                # UI on :8501 (Phase 1)
uv run python -m mcp_server                   # MCP server, stdio (Phase 4)
```

## Test, lint, evaluate
```bash
uv run pytest
uv run ruff check . && uv run ruff format --check . && uv run mypy .
uv run python -m eval.run --set core          # Phase 2
```

## Local service URLs (once added)
| Service | URL |
|---|---|
| API docs | http://localhost:8000/docs |
| Streamlit | http://localhost:8501 |
| Langfuse | http://localhost:3000 |
| MLflow | http://localhost:5000 |
| Prefect | http://localhost:4200 |

## Conventions
Branch per issue (`feature/NN-name`) → PR to `dev`. See [CI/CD and branching](../07-operations/cicd-branching.md) and [Definition of Done](../05-quality/definition-of-done.md).
