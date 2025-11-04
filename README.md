# OpenShift AI GPU Workloads - Troubleshooting Guide

This document captures the steps required to fix GPU scheduling issues for NIM Inference Services and Jupyter Workbenches in OpenShift AI environments.

## Problem Overview

When deploying GPU workloads (NIM predictors and Jupyter workbenches) in OpenShift clusters with GPU node taints, pods may fail to schedule with errors like:

```
7 node(s) had untolerated taint {g5-gpu: true}
5 Insufficient nvidia.com/gpu
```

## Root Cause

GPU nodes in OpenShift are typically tainted with both:
- `g5-gpu=true:NoSchedule` (OpenShift-specific GPU node taint)
- `nvidia.com/gpu:NoSchedule` (NVIDIA GPU taint)

Many GPU workloads only include the standard NVIDIA toleration but miss the OpenShift-specific `g5-gpu` toleration.

## Solutions

### 1. Fix NIM InferenceService GPU Scheduling

**Problem**: InferenceService pods stuck in `Pending` state due to missing GPU tolerations.

**Solution**: Add the missing `g5-gpu` toleration to the InferenceService:

```bash
# Add the missing g5-gpu toleration
oc patch inferenceservice <INFERENCE_SERVICE_NAME> -n <NAMESPACE> --type='json' -p='[
  {
    "op": "add",
    "path": "/spec/predictor/tolerations/-",
    "value": {
      "key": "g5-gpu",
      "operator": "Equal",
      "value": "true",
      "effect": "NoSchedule"
    }
  }
]'
```

**Example for our case**:
```bash
oc patch inferenceservice arhkp-rhoai -n arhkp-rhoai --type='json' -p='[
  {
    "op": "add",
    "path": "/spec/predictor/tolerations/-",
    "value": {
      "key": "g5-gpu",
      "operator": "Equal",
      "value": "true",
      "effect": "NoSchedule"
    }
  }
]'
```

**Additional optimizations applied**:
- Reduced resource requests to fit g5.2xlarge nodes: `4CPU/16Gi` requests, `7CPU/30Gi` limits
- Added GPU memory optimization: `NIM_VLLM_EXTRA_ARGS=--max-model-len=4096 --gpu-memory-utilization=0.7 --max-num-seqs=64`

### 2. Fix Jupyter Workbench GPU Scheduling

**Problem**: Workbench pods stuck in `Pending` state due to missing GPU tolerations.

**Solution**: Add the missing `g5-gpu` toleration to the Notebook resource:

```bash
# Add the missing g5-gpu toleration to the notebook
oc patch notebook <NOTEBOOK_NAME> -n <NAMESPACE> --type='json' -p='[
  {
    "op": "add",
    "path": "/spec/template/spec/tolerations/-",
    "value": {
      "key": "g5-gpu",
      "operator": "Equal",
      "value": "true",
      "effect": "NoSchedule"
    }
  }
]'

# Delete the pod to force recreation with new tolerations
oc delete pod <POD_NAME> -n <NAMESPACE>
```

**Example for our case**:
```bash
oc patch notebook rhkp-wb --type='json' -p='[
  {
    "op": "add",
    "path": "/spec/template/spec/tolerations/-",
    "value": {
      "key": "g5-gpu",
      "operator": "Equal",
      "value": "true",
      "effect": "NoSchedule"
    }
  }
]'

oc delete pod rhkp-wb-0
```

### 3. Clean Up Unschedulable Resources

**Problem**: Old Knative revisions with missing tolerations create pending pods that consume resources.

**Solution**: Remove unschedulable Knative revisions:

```bash
# List unschedulable revisions
oc get revisions -n <NAMESPACE> | grep Unschedulable

# Delete old unschedulable revisions
oc delete revision <REVISION_NAME_1> <REVISION_NAME_2> <REVISION_NAME_3> -n <NAMESPACE>
```

## Verification Steps

### Check Pod Scheduling
```bash
# Verify pods are scheduled and running
oc get pods -n <NAMESPACE>

# Check pod tolerations
oc describe pod <POD_NAME> -n <NAMESPACE> | grep -A 5 "Tolerations"
```

### Check GPU Nodes and Taints
```bash
# List GPU nodes and their taints
oc get nodes -l 'feature.node.kubernetes.io/pci-10de.present=true' \
  -o custom-columns=NAME:.metadata.name,GPU:.status.allocatable.nvidia\.com/gpu,TAINTS:.spec.taints

# Check specific node taints
oc describe node <GPU_NODE_NAME> | grep Taints
```

### Verify Service Status
```bash
# Check InferenceService status
oc get inferenceservice <NAME> -n <NAMESPACE>

# Check Notebook status
oc get notebook <NAME> -n <NAMESPACE>
```

## Complete Toleration Configuration

For GPU workloads to schedule properly, ensure both tolerations are present:

```yaml
tolerations:
- key: "g5-gpu"
  operator: "Equal"
  value: "true"
  effect: "NoSchedule"
- key: "nvidia.com/gpu"
  operator: "Exists"
  effect: "NoSchedule"
```

## Common Issues and Resolutions

### Issue: Large Image Pull Times
**Symptom**: Pods stuck in `ContainerCreating` for 3-5 minutes
**Resolution**: This is normal for CUDA-enabled Jupyter images (3-8GB). Wait for pull to complete.

### Issue: GPU Memory Errors
**Symptom**: `ValueError: The model's max seq len (131072) is larger than the maximum number of tokens that can be stored in KV cache`
**Resolution**: Add GPU memory optimization environment variables:
```yaml
env:
- name: NIM_VLLM_EXTRA_ARGS
  value: "--max-model-len=4096 --gpu-memory-utilization=0.7 --max-num-seqs=64"
```

### Issue: Resource Allocation Failures
**Symptom**: `Insufficient cpu, Insufficient memory`
**Resolution**: Adjust resource requests to fit node capacity (e.g., g5.2xlarge has ~8 vCPU, ~32Gi memory).

## Success Criteria

✅ **Pods scheduled**: No longer `Pending` due to untolerated taints
✅ **GPU allocation**: Pods successfully allocated GPU resources
✅ **Services ready**: InferenceService and Notebook show `Ready: True`
✅ **Clean environment**: No old unschedulable pods consuming resources

## Environment Details

This guide was validated on:
- **OpenShift**: 4.x cluster with GPU nodes
- **Node Types**: g5.xlarge, g5.2xlarge (AWS)
- **GPU Taints**: `g5-gpu=true:NoSchedule`, `nvidia.com/gpu:NoSchedule`
- **OpenShift AI**: Data Science projects with NIM and Jupyter workbenches
- **Images**: NVIDIA NIM containers, CUDA-enabled Jupyter notebooks

## References

- OpenShift GPU node configuration
- NVIDIA NIM deployment guides
- KServe InferenceService documentation
- Kubeflow Notebook CRD specification