# RideWise

A chat-based motorcycle and scooter buying assistant for India. You describe what you want in plain language ("commuter under ₹1.8L on-road in Pune, 60+ km/l, low maintenance") and RideWise recommends, compares and explains bikes, citing the brochure, spec sheet or manual each fact came from. Dealerships are onboarded as separate clients, each with their own inventory and documents.

RideWise is a **learning project**. It is built in phases so that each phase teaches one group of skills that AI Engineer, MLOps and Forward Deployed Engineer (FDE) roles ask for: RAG, advanced retrieval, evals, agents, MCP, multimodal ingestion, multi-tenancy, MLOps, Kubernetes and the client-facing work of an FDE.

## Start here
1. [Learning path](docs/00-learning/learning-path.md): what each phase teaches and builds, and its exit criteria
2. [Vision](docs/01-product/vision.md) and [PRD](docs/01-product/prd.md)
3. [Architecture](docs/03-technical/architecture-hld.md) and [ADRs](docs/03-technical/adr/README.md)
4. [Developer onboarding](docs/09-user-and-developer-docs/developer-onboarding.md)
5. GitHub issues, starting with issue 1

## Local setup

**Prerequisites:** Docker Desktop, Git, [`uv`](https://docs.astral.sh/uv/) (`brew install uv`; it installs Python 3.12).

```bash
git clone https://github.com/gvarun17/RideWise.git && cd RideWise
git checkout dev
cp .env.example .env
docker compose up -d          # Postgres 16 + pgvector on localhost:5432
uv sync
```

**Run the API**
```bash
uv run uvicorn api.main:app --reload
curl localhost:8000/healthz   # {"status":"ok"}
```

**Test, lint, type-check** (the same checks CI runs on every PR)
```bash
uv run pytest
uv run ruff check . && uv run ruff format --check .
uv run mypy api ingest scripts tests
```

## CI
[`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs on every pull request and on pushes to `dev` and `main`: `uv sync --locked`, ruff lint and format check, mypy, a pgvector availability check against a Postgres service container, and pytest.

## Folders
| Folder | Holds |
|---|---|
| `api/` | FastAPI app |
| `ingest/` | Extractors, schemas, chunkers, connectors |
| `retrieval/` | Search, fusion, rerank |
| `agent/` | LangGraph agent, tools, prompts |
| `mcp_server/` | MCP server |
| `ui/` | Streamlit app |
| `eval/` | Golden sets and eval harnesses |
| `pipelines/` | Prefect flows |
| `training/` | Fine-tuning scripts |
| `scripts/` | One-off and data scripts |
| `infra/` | Docker, Helm, Terraform |
| `data/` | Seed data in Git; raw documents via DVC only |
| `notes/` | Phase write-ups |
| `tests/` | Tests |

## Documentation
All project docs are in [`docs/`](docs/README.md).

## Branches
`main` and `dev` hold the docs. Code is built from scratch on `feature/NN-short-name` branches and merged into `dev` by pull request, one issue at a time. See [CI/CD and branching](docs/07-operations/cicd-branching.md).
