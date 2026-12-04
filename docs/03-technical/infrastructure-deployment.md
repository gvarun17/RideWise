# Infrastructure and Deployment

## Environments
| Env | Where | Purpose |
|---|---|---|
| local | Mac: Docker Compose (Postgres, Langfuse, MLflow), Ollama | Daily development |
| local-k8s | kind cluster on the Mac | Practise Helm, probes, rollouts for free |
| staging | AWS EKS in ap-south-1 (Mumbai) | Phase 7; brought up for sessions, torn down after |

## AWS stack (Terraform, Phase 7)
- VPC with public and private subnets, single NAT gateway (cost) or VPC endpoints
- EKS with one small on-demand node group; optional GPU node group (scale 0 → 1 only for vLLM sessions)
- RDS PostgreSQL 16 with pgvector (smallest instance class that supports it), automated backups
- S3 buckets: DVC remote, eval reports
- ECR repositories: api, worker, ui
- Secrets Manager for API keys; IRSA for pod access
- Remote state in S3 with locking

## Kubernetes (Helm chart `infra/helm/ridewise`)
- Deployments: `api`, `ui`, `worker` (Prefect agent), `litellm`, optional `vllm`
- Namespaces: `ridewise-staging`, plus observability (`monitoring` with kube-prometheus-stack, `langfuse`)
- Probes on `/healthz` and `/readyz`; resource requests/limits; HPA on the API
- Config via ConfigMap; secrets via External Secrets or CSI driver from Secrets Manager

## Cost guardrails
- `make cloud-up` / `make cloud-down`; nothing left running overnight
- AWS Budgets alert at a monthly ceiling (set in [budget model](../06-project-management/budget-cost-model.md))
- GPU sessions time-boxed (for example 2 hours) and destroyed after

## Deployment
GitHub Actions builds images, scans them, pushes to ECR via OIDC, and runs `helm upgrade --install` into staging. See [CI/CD](../07-operations/cicd-branching.md).
