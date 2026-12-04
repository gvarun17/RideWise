# CI/CD and Branching

## Branches
- `main`: docs and released states. Protected.
- `dev`: integration branch. All feature PRs target `dev`.
- `feature/NN-short-name`: one branch per issue (`NN` = issue number).
- Release: PR `dev` → `main` at the end of each phase, tagged `phase-N`.

## CI (GitHub Actions) — grows by phase
| Workflow | Runs | Added in |
|---|---|---|
| `ci.yml` | ruff, mypy, pytest (with Postgres service) | Phase 0 (#01) |
| `eval.yml` | CI eval subset; posts scorecard as PR comment; fails below thresholds | Phase 6 (#49) |
| `security.yml` | gitleaks, pip-audit, Trivy (images), tfsec/checkov (Terraform) | Phase 7 (#55) |
| `build-deploy.yml` | Build images, push to ECR via OIDC, `helm upgrade` to staging | Phase 7 (#55) |
| `nightly.yml` | Full eval suite, drift checks | Phase 6 (#48, #50) |

## Secrets
No cloud keys in GitHub. AWS access by OIDC role. Model API keys in GitHub encrypted secrets for CI evals, and in AWS Secrets Manager for runtime.

## PR checklist
Links the issue · tests pass · eval evidence if retrieval/prompt/model changed · docs updated · no raw documents or PII.
