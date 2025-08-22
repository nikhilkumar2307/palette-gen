# Palette Generator - DigitalOcean Kubernetes Setup

React application for generating color palettes deployed on DigitalOcean Kubernetes with High Availability.

## Prerequisites

```bash
# Install required tools
brew install doctl kubectl

# Verify installations
doctl version && kubectl version --client
```

## DigitalOcean Setup

### 1. Authentication
```bash
# Create API token at: https://cloud.digitalocean.com/account/api/tokens
doctl auth init
# Paste your API token
```

### 2. Create HA Kubernetes Cluster
```bash
doctl kubernetes cluster create palette-gen-cluster \
  --region blr1 \
  --version 1.33.1-do.3 \
  --ha=true \
  --auto-upgrade=false \
  --enable-routing-agent=false \
  --node-pool "name=pool-main;size=s-2vcpu-4gb;count=2;auto-scale=true;min-nodes=2;max-nodes=3"
```

### 3. Configure kubectl
```bash
doctl kubernetes cluster kubeconfig save palette-gen-cluster
kubectl get nodes
```

## Deployment

### 1. Deploy application and metrics server to Kubernetes
```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl apply -f Deployment/deployment.yaml
kubectl apply -f Deployment/service.yaml
kubectl apply -f Deployment/hpa.yaml
```

### 2. Get Application URL
```bash
kubectl get service palette-gen-loadbalancer -w
# Wait for EXTERNAL-IP, then access: http://EXTERNAL-IP
```

### 3. Verify HA Setup
```bash
# Check pods are on different nodes
kubectl get pods -o wide

# Verify auto-scaling is configured
kubectl describe hpa palette-gen-hpa
```

## Performance Testing

### 1. Setup
```bash
cd PerformanceTesting
pip3 install -r requirements.txt
```

### 2. Run Tests
```bash
# Get LoadBalancer IP
kubectl get service palette-gen-loadbalancer

# Basic load test
python run_tests.py --host http://$LB_IP --scenario load_test
```

### 3. Monitor Scaling
```bash
# Watch pods scale
kubectl get pods -l app=palette-gen -w

# Watch HPA metrics
kubectl get hpa palette-gen-hpa -w
```

## Monitoring

```bash
# Check application health
kubectl get pods -l app=palette-gen
kubectl logs -l app=palette-gen --tail=50

# Monitor resource usage
kubectl top pods
kubectl top nodes
```

## Scaling Configuration

- **Min replicas**: 2
- **Max replicas**: 6
- **Scale up**: CPU > 70% or Memory > 80%
- **Scale down**: After 5 minutes of low usage
