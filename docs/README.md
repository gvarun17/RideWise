# RideWise: Documentation

Everything written before and while building the app, organized by the question each answers. **Status** shows what is real content and what needs your input.

| Folder | Answers | Docs | Status |
|---|---|---|---|
| [00-learning](00-learning) | What I learn and why | [learning path](00-learning/learning-path.md), [skills matrix](00-learning/skills-matrix.md), [glossary](00-learning/glossary.md) | Written |
| [01-product](01-product) | Why and what | [vision](01-product/vision.md), [PRD](01-product/prd.md), [user stories](01-product/user-stories.md), [competitor analysis](01-product/competitor-analysis.md), [roadmap/MVP](01-product/roadmap-mvp.md) | Written; competitor analysis is a skeleton needing research |
| [02-design](02-design) | How it looks and talks | [personas](02-design/user-research-personas.md), [user flows](02-design/user-flows.md), [content guide](02-design/content-guide.md) | Starter versions |
| [03-technical](03-technical) | How it is built | [SRS](03-technical/srs.md), [architecture](03-technical/architecture-hld.md), [component design](03-technical/component-design-lld.md), [ADRs](03-technical/adr/README.md), [data model](03-technical/data-model.md), [OpenAPI](03-technical/api-spec/openapi.yaml), [integrations](03-technical/integration-specs.md), [infrastructure](03-technical/infrastructure-deployment.md), [spikes](03-technical/technical-spikes.md) | Written; spike results pending |
| [04-security-compliance](04-security-compliance) | How it is protected and legal | [threat model](04-security-compliance/threat-model.md), [AI guardrails](04-security-compliance/ai-guardrails.md), [privacy/DPDP](04-security-compliance/privacy-dpdp.md), [data licence register](04-security-compliance/data-licence-register.md) | Engineering drafts |
| [05-quality](05-quality) | How quality is proven | [test strategy](05-quality/test-strategy.md), [evaluation plan](05-quality/evaluation-plan.md), [load test plan](05-quality/performance-load-test-plan.md), [definition of done](05-quality/definition-of-done.md) | Written; thresholds set after Phase 2 baseline |
| [06-project-management](06-project-management) | How work is run | [plan](06-project-management/project-plan.md), [risks & open decisions](06-project-management/risk-register.md), [budget model](06-project-management/budget-cost-model.md), [backlog](06-project-management/backlog.md) | Written; budget needs real prices |
| [07-operations](07-operations) | How it is shipped and run | [CI/CD & branching](07-operations/cicd-branching.md), [release & rollback](07-operations/release-rollback.md), [observability/SLOs](07-operations/observability-slo.md), [incident response](07-operations/incident-response.md), [runbooks](07-operations/runbooks) | Written; drills pending |
| [08-fde](08-fde) | How a client deployment is run | [engagement playbook](08-fde/engagement-playbook.md), [discovery template](08-fde/discovery-template.md), [scope/SOW template](08-fde/scope-sow-template.md), [handover runbook template](08-fde/handover-runbook-template.md), [case study template](08-fde/case-study-template.md) | Templates; filled in Phase 8 |
| [09-user-and-developer-docs](09-user-and-developer-docs) | How people use and maintain it | [developer onboarding](09-user-and-developer-docs/developer-onboarding.md), [API docs](09-user-and-developer-docs/api-docs.md), [user guide](09-user-and-developer-docs/user-guide.md), [dealer onboarding guide](09-user-and-developer-docs/dealer-onboarding-guide.md), [changelog](09-user-and-developer-docs/CHANGELOG.md) | Written |

## Reading order
Learning path → Vision → PRD → Architecture → ADRs → Evaluation plan → Definition of Done.

## Conventions
- Targets are planning values until measured.
- Decisions go in ADRs (never rewritten, only superseded).
- Every phase ends with a short write-up in `notes/phase-N.md` (what changed, before/after numbers, what I learned). These notes become the case study and interview material.
- No diagrams in these docs; architecture is described in text and tables.
- Update the status column when a doc matures.
