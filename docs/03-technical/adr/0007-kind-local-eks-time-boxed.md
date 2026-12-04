# ADR 0007: kind locally; EKS only in time-boxed sessions
**Status:** Accepted
**Context:** Kubernetes and EKS experience are worth showing, but an always-on EKS cluster plus GPU node is expensive for a learning project.
**Decision:** Develop Helm charts against kind on the Mac. Bring EKS up with Terraform for focused sessions and destroy it afterwards. GPU nodes only for the vLLM spike.
**Alternatives:** ECS Fargate (cheaper, less K8s learning); always-on EKS (simplest, costly).
**Consequences:** Terraform must be fully reproducible and destroy cleanly. Staging is not always available; that is acceptable.
