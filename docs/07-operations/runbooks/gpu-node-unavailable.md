# Runbook: GPU node unavailable
1. `kubectl get pods -n ridewise-staging` shows vLLM `Pending`; describe the pod for scheduling errors.
2. Check the GPU node group scaling and the region's capacity for the instance type; try another type or availability zone.
3. While waiting: LiteLLM keeps using the hosted model; fallback is template answers only.
4. End of session: scale the GPU node group to 0 so it is not billed.
