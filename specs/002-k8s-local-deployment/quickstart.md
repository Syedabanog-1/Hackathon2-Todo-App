# Quickstart Guide: Deploy Todo App to Minikube

**Feature**: 002-k8s-local-deployment
**Target**: Local Kubernetes deployment via Minikube
**Time to Deploy**: < 5 minutes
**Date**: 2025-12-11

---

## Prerequisites

### Required Tools

Ensure the following tools are installed and working:

| Tool | Minimum Version | Purpose | Installation |
|------|-----------------|---------|--------------|
| **Docker** | 20.10+ | Container runtime | [Get Docker](https://docs.docker.com/get-docker/) |
| **Minikube** | 1.30+ | Local Kubernetes cluster | [Install Minikube](https://minikube.sigs.k8s.io/docs/start/) |
| **kubectl** | 1.27+ | Kubernetes CLI | [Install kubectl](https://kubernetes.io/docs/tasks/tools/) |
| **Helm** | 3.12+ | Kubernetes package manager | [Install Helm](https://helm.sh/docs/intro/install/) |
| **Git** | Any | Repository cloning | Pre-installed on most systems |

**Optional Tools**:
- **kubectl-ai**: AI-assisted YAML generation
- **kagent**: MCP-based Kubernetes automation

### System Requirements

- **RAM**: 8GB minimum (Minikube will use 4GB)
- **CPU**: 4 cores minimum (Minikube will use 2 cores)
- **Disk**: 20GB free space
- **OS**: Linux, macOS, or Windows with WSL2

### Verify Installations

```bash
# Check Docker
docker --version
docker ps

# Check Minikube
minikube version

# Check kubectl
kubectl version --client

# Check Helm
helm version
```

---

## Step 1: Clone Repository

```bash
# Clone the repository
git clone https://github.com/Syedabanog-1/Hackathon2-Todo-App.git
cd Hackathon2-Todo-App
```

---

## Step 2: Configure OpenAI API Key

The application requires an OpenAI API key to function.

```bash
# Create .env file if it doesn't exist
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=your_openai_api_key_here
nano .env  # or use your preferred editor

# Export for use in deployment
export OPENAI_API_KEY="your_openai_api_key_here"
```

**Get an OpenAI API Key**:
1. Visit https://platform.openai.com/
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key (you won't see it again)

---

## Step 3: Start Minikube

```bash
# Start Minikube with recommended resources
minikube start --cpus=2 --memory=4096 --driver=docker

# Enable required addons
minikube addons enable ingress
minikube addons enable metrics-server

# Verify Minikube is running
minikube status
kubectl cluster-info
```

**Expected Output**:
```
✅ minikube v1.30.1 on Ubuntu 22.04
✨ Using the docker driver
👍 Starting control plane node minikube in cluster minikube
🚜 Pulling base image ...
🔥 Creating docker container (CPUs=2, Memory=4096MB) ...
🐳 Preparing Kubernetes v1.27.0 on Docker 24.0.0 ...
🔎 Verifying Kubernetes components...
🌟 Enabled addons: ingress, metrics-server
🏄 Done! kubectl is now configured to use "minikube" cluster
```

---

## Step 4: Build Docker Image

```bash
# Build the Docker image
docker build -f deployment/docker/Dockerfile -t todo-app:latest .

# Load image into Minikube
minikube image load todo-app:latest

# Verify image is available in Minikube
minikube image ls | grep todo-app
```

**Note**: Building the image takes 2-3 minutes on first run. Subsequent builds are faster due to layer caching.

---

## Step 5: Deploy with Helm

```bash
# Create Kubernetes Secret for OpenAI API key
kubectl create secret generic todo-app-secret \
  --from-literal=openai-api-key="$OPENAI_API_KEY"

# Install the Helm chart
helm install todo-app ./deployment/helm/todo-app \
  --set openai.existingSecret=todo-app-secret

# Wait for deployment to be ready (30-60 seconds)
kubectl wait --for=condition=available --timeout=90s deployment/todo-app
```

**Expected Output**:
```
NAME: todo-app
LAST DEPLOYED: 2025-12-11
NAMESPACE: default
STATUS: deployed
REVISION: 1
TEST SUITE: None
NOTES:
...
deployment.apps/todo-app condition met
```

---

## Step 6: Access the Application

### Option A: Via Minikube Tunnel (Recommended)

```bash
# Start Minikube tunnel (requires sudo password)
minikube tunnel

# In a new terminal, get the external IP
kubectl get service todo-app

# Access the application
# Open browser to: http://<EXTERNAL-IP>:8000/chatkit
```

### Option B: Via Port Forwarding

```bash
# Forward local port 8000 to service
kubectl port-forward service/todo-app 8000:8000

# Access the application
# Open browser to: http://localhost:8000/chatkit
```

### Option C: Via Minikube Service Command

```bash
# Get the URL (opens browser automatically)
minikube service todo-app --url

# Example output: http://192.168.49.2:31234
# Open this URL in your browser and append /chatkit
```

---

## Step 7: Verify Deployment

```bash
# Check pod status
kubectl get pods -l app=todo-app

# Check logs
kubectl logs -l app=todo-app --tail=50

# Check health endpoint
EXTERNAL_IP=$(kubectl get service todo-app -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
curl http://$EXTERNAL_IP:8000/health

# Expected response:
# {"status":"healthy","service":"ai-chatbot-todo-manager","agent_initialized":true,"session_id":"..."}
```

**Pod Should Be Running**:
```
NAME                        READY   STATUS    RESTARTS   AGE
todo-app-7d4b8c9f5d-xyz12   1/1     Running   0          2m
```

---

## Quick Test

Test the application with a simple task:

1. **Open Chat Interface**: http://`<EXTERNAL-IP>`:8000/chatkit
2. **Create a Task**: Type "Add a task to test deployment"
3. **Verify Persistence**: Restart the pod and check if the task persists

```bash
# Delete pod (Kubernetes will recreate it automatically)
kubectl delete pod -l app=todo-app

# Wait for new pod to be ready
kubectl wait --for=condition=ready pod -l app=todo-app

# Access application again and verify task still exists
```

---

## Common Operations

### View Logs

```bash
# Tail logs
kubectl logs -f -l app=todo-app

# View last 100 lines
kubectl logs -l app=todo-app --tail=100

# View logs from previous pod (if crashed)
kubectl logs -l app=todo-app --previous
```

### Update Configuration

```bash
# Edit ConfigMap
kubectl edit configmap todo-app-config

# Restart pods to pick up changes
kubectl rollout restart deployment/todo-app
```

### Scale Deployment

**Note**: Limited to 1 replica due to SQLite constraint

```bash
# View current replica count
kubectl get deployment todo-app

# Scaling to multiple replicas requires database migration
# (out of scope for this feature)
```

### Upgrade Helm Release

```bash
# After code changes, rebuild image
docker build -f deployment/docker/Dockerfile -t todo-app:v2.0.0 .
minikube image load todo-app:v2.0.0

# Upgrade Helm release
helm upgrade todo-app ./deployment/helm/todo-app \
  --set image.tag=v2.0.0 \
  --set openai.existingSecret=todo-app-secret

# Check rollout status
kubectl rollout status deployment/todo-app
```

### Rollback Deployment

```bash
# View revision history
helm history todo-app

# Rollback to previous version
helm rollback todo-app

# Rollback to specific revision
helm rollback todo-app 1
```

---

## Troubleshooting

### Pod Not Starting

```bash
# Check pod status
kubectl describe pod -l app=todo-app

# Common issues:
# - ImagePullBackOff: Image not loaded into Minikube
# - CrashLoopBackOff: Check logs for application errors
# - Pending: Check resource availability
```

**Solution for ImagePullBackOff**:
```bash
minikube image load todo-app:latest
kubectl rollout restart deployment/todo-app
```

### Application Not Accessible

```bash
# Check service endpoints
kubectl get endpoints todo-app

# Verify service is routing to pods
kubectl get service todo-app -o wide

# Check if LoadBalancer has external IP
minikube tunnel  # Must be running for LoadBalancer type
```

### OpenAI API Errors

```bash
# Verify Secret exists and contains key
kubectl get secret todo-app-secret

# Check Secret value (base64 encoded)
kubectl get secret todo-app-secret -o jsonpath='{.data.openai-api-key}' | base64 -d

# Recreate Secret with correct API key
kubectl delete secret todo-app-secret
kubectl create secret generic todo-app-secret \
  --from-literal=openai-api-key="$OPENAI_API_KEY"

# Restart deployment
kubectl rollout restart deployment/todo-app
```

### Database Not Persisting

```bash
# Check PVC status
kubectl get pvc todo-app-pvc

# Verify PVC is bound
kubectl describe pvc todo-app-pvc

# Check if volume is mounted
kubectl describe pod -l app=todo-app | grep -A 5 "Mounts:"
```

### Minikube Out of Resources

```bash
# Check Minikube resource usage
kubectl top nodes
kubectl top pods

# Restart Minikube with more resources
minikube stop
minikube delete
minikube start --cpus=4 --memory=8192
```

---

## Cleanup

### Remove Application

```bash
# Uninstall Helm release
helm uninstall todo-app

# Delete Secret
kubectl delete secret todo-app-secret

# Verify cleanup
kubectl get all -l app=todo-app
```

### Stop Minikube

```bash
# Stop Minikube (preserves cluster state)
minikube stop

# Delete Minikube cluster (removes all data)
minikube delete
```

---

## Next Steps

### Enable Ingress Access

```bash
# Enable Ingress addon (if not already enabled)
minikube addons enable ingress

# Add hostname to /etc/hosts
echo "$(minikube ip) todo-app.local" | sudo tee -a /etc/hosts

# Install with Ingress enabled
helm upgrade todo-app ./deployment/helm/todo-app \
  --set ingress.enabled=true \
  --set openai.existingSecret=todo-app-secret

# Access via hostname
curl http://todo-app.local
# Open browser: http://todo-app.local/chatkit
```

### Integrate kubectl-ai

```bash
# Install kubectl-ai (if not installed)
# Follow: https://github.com/sozercan/kubectl-ai

# Generate Deployment manifest
kubectl-ai "Create a deployment for todo-app with 1 replica, 512Mi memory, health checks on /health"

# Validate existing manifests
kubectl-ai "Review this deployment for security issues" < deployment/helm/todo-app/templates/deployment.yaml
```

### Configure kagent

```bash
# Configure kagent for Minikube cluster
./deployment/kagent/kubeconfig-setup.sh

# Test natural language commands
kagent "What pods are running?"
kagent "Show me the todo-app logs"
```

---

## Performance Benchmarks

**Deployment Times** (measured on MacBook Pro M1, 16GB RAM):

| Operation | Time | Notes |
|-----------|------|-------|
| Minikube Start | 60s | First run downloads images |
| Docker Build | 180s | First build, includes pip install |
| Docker Build (cached) | 8s | Only code changes |
| Image Load to Minikube | 15s | Transfer image to cluster |
| Helm Install | 45s | Includes pod startup |
| Total (first deploy) | ~5min | Includes all steps |
| Total (redeploy) | ~1min | Code change → running |

**Resource Usage**:
- Minikube VM: 2 CPUs, 4GB RAM
- Todo App Pod: 250m CPU request, 512Mi RAM request
- Total System: ~6GB RAM in use

---

## Additional Resources

- **Feature Specification**: [spec.md](./spec.md)
- **Implementation Plan**: [plan.md](./plan.md)
- **Technology Research**: [research.md](./research.md)
- **Data Model**: [data-model.md](./data-model.md)
- **Example Manifests**: [contracts/](./contracts/)

**External Documentation**:
- [Minikube Documentation](https://minikube.sigs.k8s.io/docs/)
- [Helm Documentation](https://helm.sh/docs/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

**Quickstart Complete!** 🎉

Your AI Todo App is now running on local Kubernetes. Access the chat interface and start managing your tasks with natural language!