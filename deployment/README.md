# NeMo Microservices Deployment for OpenShift

Independent deployment manifests for NVIDIA NeMo microservices, free from NVIDIA fork dependency.

## Overview

This deployment structure provides a clean, Helm-based approach to deploying NeMo microservices infrastructure and operators without relying on Ansible or NVIDIA's fork.

## Structure

```
deployment/
├── infra/              # Infrastructure components (Helm umbrella chart)
├── operators/          # NeMo and NIM operators (Coming next)
└── samples/            # NeMo microservice samples (Coming next)
```

## Quick Deploy

### Step 1: Deploy Infrastructure (Current)

Single Helm command deploys all infrastructure:

```bash
# Add Helm repositories
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo add argo https://argoproj.github.io/argo-helm
helm repo add milvus https://zilliztech.github.io/milvus-helm/
helm repo add open-telemetry https://open-telemetry.github.io/opentelemetry-helm-charts
helm repo update

# Build dependencies
cd infra/nemo-infra
helm dependency build

# Deploy
helm install nemo-infra . -n arhkp-rhoai --wait --timeout=20m
```

**What gets deployed:**
- 5x PostgreSQL databases
- MLflow (experiment tracking)
- Argo Workflows (job orchestration)
- Milvus (vector database)
- OpenTelemetry (observability)
- Jupyter (development)

### Step 2: Deploy Operators (Next)

Deploy NeMo and NIM operators:

```bash
cd operators/
helm install nemo-operators . -n arhkp-rhoai
```

### Step 3: Deploy NeMo Samples (Final)

Deploy NeMo microservices:

```bash
cd samples/
kubectl apply -f nemo-samples.yaml
```

## Benefits Over Ansible Approach

✅ **Single command deployment** - No multi-step Ansible playbook
✅ **Pure Helm** - Standard Kubernetes tooling
✅ **No fork dependency** - Standalone manifests
✅ **Version controlled** - All configs in Git
✅ **Rollback capable** - `helm rollback nemo-infra`
✅ **Easy customization** - Edit `values.yaml`
✅ **Reusable** - Deploy to any namespace

## Customization

Edit `infra/nemo-infra/values.yaml`:

```yaml
global:
  storageClass: "your-storage-class"  # Change storage class

datastore:
  enabled: true  # Toggle components

datastore-pg:
  auth:
    password: "your-password"  # Update credentials
```

## Cleanup

```bash
helm uninstall nemo-infra -n arhkp-rhoai
```

## Next Steps

Now that the infrastructure Helm chart is complete, we'll create:

1. **Operators Helm chart** - For NeMo and NIM operators
2. **Samples manifests** - For NeMo microservice CRs

This completes the migration away from NVIDIA's Ansible-based fork!
