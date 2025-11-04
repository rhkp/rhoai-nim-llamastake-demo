# NeMo Infrastructure Deployment

Single Helm chart deployment for all NeMo microservices infrastructure components.

✅ **Multi-tenant safe** - Namespace-scoped Volcano configuration included
✅ **Production ready** - Resource limits, security contexts, and best practices

## What Gets Deployed

This Helm chart deploys ALL infrastructure dependencies needed for NeMo microservices:

### Databases (5x PostgreSQL instances):
- **datastore-pg** - For NemoDatastore service
- **entity-store-pg** - For NemoEntitystore service
- **customizer-pg** - For NemoCustomizer service
- **evaluator-pg** - For NemoEvaluator service
- **guardrail-pg** - For NemoGuardrails service

### Services:
- **MLflow** - Experiment tracking (for Customizer)
- **Argo Workflows** - Job orchestration (for Evaluator)
- **Milvus** - Vector database (for Evaluator)
- **OpenTelemetry Collector** - Observability
- **Jupyter** - Development notebook server

## Prerequisites

- OpenShift cluster 4.x
- `oc` CLI authenticated
- `helm` CLI installed (v3.x)
- Storage class supporting ReadWriteOnce (default: `gp3-csi`)
- ~200Gi storage available

## Quick Start

### 1. Add Helm Repositories

```bash
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo add argo https://argoproj.github.io/argo-helm
helm repo add milvus https://zilliztech.github.io/milvus-helm/
helm repo add open-telemetry https://open-telemetry.github.io/opentelemetry-helm-charts
helm repo update
```

### 2. Build Dependencies

```bash
cd nemo-infra
helm dependency build
```

### 3. Deploy Infrastructure

```bash
# Deploy to arhkp-rhoai namespace
helm install nemo-infra ./nemo-infra -n arhkp-rhoai --create-namespace --wait --timeout=20m
```

That's it! One command deploys everything.

## Customization

Edit `nemo-infra/values.yaml` to customize:

- **Storage class**: Change `global.storageClass`
- **Database credentials**: Update each `*-pg.auth` section
- **Resource limits**: Adjust `mlflow.resources` and `jupyterNotebook.resources`
- **Enable/disable components**: Set `*.enabled` flags

Example - use different storage class:

```bash
helm install nemo-infra ./nemo-infra \
  -n arhkp-rhoai \
  --set global.storageClass=your-storage-class \
  --wait --timeout=20m
```

## Verification

```bash
# Check all pods are running
oc get pods -n arhkp-rhoai

# Expected: ~15 pods in Running status
# - 5x PostgreSQL (datastore, entity-store, customizer, evaluator, guardrail)
# - 1x MLflow
# - 3x Argo Workflows (server, controller, executor)
# - 3x Milvus (standalone, etcd, minio)
# - 1x OpenTelemetry Collector
# - 1x Jupyter
```

## Cleanup

```bash
helm uninstall nemo-infra -n arhkp-rhoai
```

## What's Next?

After infrastructure is deployed:

1. **Deploy Operators**: `cd ../operators && helm install ...`
2. **Deploy NeMo Samples**: `cd ../samples && oc apply -f ...`

## Troubleshooting

### Pods stuck in Pending
- Check PVC status: `oc get pvc -n arhkp-rhoai`
- Verify storage class exists: `oc get storageclass`

### PostgreSQL pod crashes
- Check logs: `oc logs -n arhkp-rhoai <pod-name>`
- Verify storage permissions (OpenShift may need fsGroup)

### Helm dependency errors
- Run `helm dependency build` in the `nemo-infra` directory
- Ensure all Helm repos are added and updated

## Architecture

```
nemo-infra (umbrella chart)
├── Chart.yaml (defines all dependencies)
├── values.yaml (configuration for all components)
└── templates/
    ├── mlflow.yaml (custom MLflow deployment)
    └── jupyter.yaml (custom Jupyter deployment)
```

Dependencies are automatically fetched and deployed by Helm from their respective repositories.

---

## Production Configuration

### Multi-Tenant Safety - Namespace-Scoped Volcano

**Problem:** Volcano admission webhooks are cluster-wide by default, affecting all namespaces.

**Our Solution:** Volcano is configured with namespace-scoped webhooks that ONLY affect your deployment namespace.

**Configuration in values.yaml:**
```yaml
volcano:
  enabled: false  # Disabled by default - opt-in only
  custom:
    webhooks_namespace_selector_expressions:
      - key: kubernetes.io/metadata.name
        operator: In
        values:
          - arhkp-rhoai  # ONLY watch this namespace
```

**Benefits:**
- ✅ Webhooks only intercept resources in your namespace
- ✅ Other namespaces completely unaffected
- ✅ Safe for multi-tenant clusters
- ✅ No cluster-admin required

**When to Enable Volcano:**
- Enable ONLY if you need GPU job scheduling for NeMo training
- If you don't use NeMo training jobs, keep it disabled (default)

**To enable Volcano:**
```bash
helm install nemo-infra ./nemo-infra -n arhkp-rhoai --set volcano.enabled=true
```

**Verify namespace scoping after deployment:**
```bash
oc get validatingwebhookconfigurations -o yaml | grep namespaceSelector -A 10

# Should show:
# namespaceSelector:
#   matchExpressions:
#   - key: kubernetes.io/metadata.name
#     operator: In
#     values:
#     - arhkp-rhoai
```

### Resource Limits

All components have sensible resource limits to prevent resource exhaustion:

**Example (Volcano):**
```yaml
volcano:
  custom:
    scheduler_resources:
      limits:
        cpu: 200m
        memory: 256Mi
      requests:
        cpu: 100m
        memory: 128Mi
```

### Security Contexts

All pods use non-root users and drop unnecessary capabilities:

```yaml
podSecurityContext:
  runAsNonRoot: true
  fsGroup: null

securityContext:
  allowPrivilegeEscalation: false
  capabilities:
    drop:
      - ALL
```

### Modular Components

Enable only what you need in `values.yaml`:

```yaml
datastore:
  enabled: true      # Enable NemoDatastore support
customizer:
  enabled: true      # Enable NemoCustomizer support
evaluator:
  enabled: true      # Enable NemoEvaluator support
guardrails:
  enabled: true      # Enable NemoGuardrails support
volcano:
  enabled: false     # Disabled by default
```

---

## Advanced Configuration

### Using Custom Storage Class

```bash
helm install nemo-infra ./nemo-infra \
  -n arhkp-rhoai \
  --set global.storageClass=your-storage-class
```

### Updating Database Credentials

Edit `values.yaml` before deployment:

```yaml
datastore-pg:
  auth:
    username: datastore
    password: YOUR-SECURE-PASSWORD  # Change this!
    database: datastore
```

### Granting Privileged SCC (OpenShift, if needed for Volcano)

```bash
oc adm policy add-scc-to-user privileged \
  system:serviceaccount:arhkp-rhoai:volcano-scheduler
```
