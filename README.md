# RideWise

A chat-based motorcycle and scooter buying assistant for India. You describe what you want in plain language ("commuter under ₹1.8L on-road in Pune, 60+ km/l, low maintenance") and RideWise recommends, compares and explains bikes, citing the brochure, spec sheet or manual each fact came from. Dealerships are onboarded as separate clients, each with their own inventory and documents.

RideWise is a **learning project**. It is built in phases so that each phase teaches one group of skills that AI Engineer, MLOps and Forward Deployed Engineer (FDE) roles ask for: RAG, advanced retrieval, evals, agents, MCP, multimodal ingestion, multi-tenancy, MLOps, Kubernetes and the client-facing work of an FDE.

## Start here
1. [Learning path](docs/00-learning/learning-path.md): what each phase teaches and builds, and its exit criteria
2. [Vision](docs/01-product/vision.md) and [PRD](docs/01-product/prd.md)
3. [Architecture](docs/03-technical/architecture-hld.md) and [ADRs](docs/03-technical/adr/README.md)
4. [Developer onboarding](docs/09-user-and-developer-docs/developer-onboarding.md)
5. GitHub issues, starting with issue 1

## Documentation
All project docs are in [`docs/`](docs/README.md).

## Branches
`main` and `dev` hold the docs. Code is built from scratch on `feature/NN-short-name` branches and merged into `dev` by pull request, one issue at a time. See [CI/CD and branching](docs/07-operations/cicd-branching.md).
