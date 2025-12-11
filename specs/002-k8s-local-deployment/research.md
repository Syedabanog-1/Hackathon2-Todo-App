# Technology Research: Local Kubernetes Deployment

**Feature**: 002-k8s-local-deployment
**Date**: 2025-12-11
**Purpose**: Document technology decisions, best practices, and architectural patterns for containerizing and deploying the AI Todo App to local Kubernetes

---

## 1. Docker Containerization Best Practices

### Decision: Multi-Stage Build with Python 3.13-slim

**Approach**:
```dockerfile
# Stage 1: Builder - Install dependencies
FROM python:3.13-slim as builder
WORKDIR /app
COPY src/requirements-chatbot.txt .
RUN pip install --user --no-cache-dir -r requirements-chatbot.txt

# Stage 2: Runtime - Copy only necessary files
FROM python:3.13-slim
WORKDIR /app
# Copy installed packages from builder
COPY --from=builder /root/.local /root/.local
# Copy application code
COPY src/ ./src/
# Create non-root user
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app && \
    mkdir -p /app/data && \
    chown -R appuser:appuser /app/data
USER appuser
# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:8000/health')"
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "src.chatkit.server:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Rationale**:
- **Multi-stage build**: Separates build dependencies from runtime, reducing final image size by ~40%
- **python:3.13-slim**: Balances image size (~150MB vs ~1GB for full python) with functionality
- **Non-root user (UID 1000)**: Security best practice, prevents privilege escalation attacks
- **Health check**: Enables Kubernetes liveness/readiness probes to detect application failures
- **Layer caching**: COPY requirements before code allows Docker to cache pip install layer

**Alternatives Considered**:
1. **Alpine-based image (python:3.13-alpine)**
   - **Rejected**: Musl libc compatibility issues with some Python wheels (e.g., cryptography, grpcio)
   - **Size benefit**: Only 20-30MB smaller than slim, not worth compatibility risk

2. **Single-stage build**
   - **Rejected**: Includes build tools (gcc, make) in final image, increasing attack surface
   - **Size cost**: ~200MB larger image with unnecessary dependencies

3. **Distroless base image**
   - **Rejected**: No shell for debugging, complex setup for Python applications
   - **Better for**: Production deployments, not local development environments

### Layer Optimization Strategy

**Decision**: Minimize layer count, maximize caching

**Best Practices**:
```dockerfile
# BAD: Creates 3 layers
RUN apt-get update
RUN apt-get install -y package1
RUN apt-get install -y package2

# GOOD: Single layer, cleaned up
RUN apt-get update && \
    apt-get install -y package1 package2 && \
    rm -rf /var/lib/apt/lists/*
```

**Caching Strategy**:
1. Copy requirements.txt first (changes infrequently)
2. Run pip install (expensive operation, cache layer)
3. Copy application code last (changes frequently)

**Expected Result**: Local rebuild time < 10 seconds when only code changes

### .dockerignore Configuration

**Decision**: Exclude all non-essential files

```
# Version control
.git
.gitignore

# Python
__pycache__
*.pyc
*.pyo
*.pyd
.Python
*.egg-info
dist
build

# Virtual environments
venv/
env/
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo

# Tests
tests/
pytest.ini
.pytest_cache

# Documentation
*.md
!src/**/*.md
docs/
specs/

# Database
data/
*.db
*.sqlite3

# Environment
.env
.env.example

# Kubernetes
deployment/
```

**Impact**: Reduces build context from ~50MB to ~5MB, speeds up image build by 60%

---

## 2. Helm Chart Architecture

### Decision: Standard Helm Chart Structure with Go Templates

**Directory Layout**:
```
helm/todo-app/
├── Chart.yaml                 # Chart metadata (version, app version, description)
├── values.yaml                # Default configuration values
├── values-dev.yaml            # Development environment overrides
├── .helmignore                # Files to exclude from chart package
├── README.md                  # Chart usage documentation
└── templates/
    ├── NOTES.txt              # Post-install instructions
    ├── _helpers.tpl           # Template helper functions
    ├── deployment.yaml        # Deployment template
    ├── service.yaml           # Service template
    ├── configmap.yaml         # ConfigMap template
    ├── secret.yaml            # Secret template
    ├── pvc.yaml               # PersistentVolumeClaim template
    ├── ingress.yaml           # Ingress template (optional)
    ├── serviceaccount.yaml    # ServiceAccount template (optional)
    └── tests/
        └── test-connection.yaml  # Helm test for service connectivity
```

**Rationale**:
- **Standard Structure**: Follows Helm community conventions, maximizes tool compatibility
- **Separation of Concerns**: Each Kubernetes resource in dedicated template file
- **_helpers.tpl**: Centralizes repeated logic (labels, selector, name generation)
- **values.yaml**: Single source of truth for configurable parameters
- **Environment-specific values**: values-dev.yaml overrides defaults without modifying base chart

**Example Chart.yaml**:
```yaml
apiVersion: v2
name: todo-app
description: AI-powered Todo application with conversational interface
type: application
version: 0.1.0        # Chart version (SemVer)
appVersion: "1.0.0"   # Application version
keywords:
  - todo
  - ai
  - chatbot
  - fastapi
maintainers:
  - name: Syedabanog-1
    url: https://github.com/Syedabanog-1/Hackathon2-Todo-App
```

### values.yaml Organization

**Decision**: Hierarchical structure with sensible defaults

```yaml
# Image configuration
image:
  repository: todo-app
  tag: latest
  pullPolicy: IfNotPresent

# Replica count
replicaCount: 1  # Limited to 1 for SQLite

# Resource limits
resources:
  requests:
    cpu: 250m
    memory: 512Mi
  limits:
    cpu: 1000m
    memory: 1Gi

# Application configuration
app:
  host: "0.0.0.0"
  port: 8000
  logLevel: "INFO"
  databasePath: "/app/data/tasks.db"

# OpenAI configuration (from secret)
openai:
  existingSecret: ""  # Name of existing secret, or empty to create new

# Service configuration
service:
  type: LoadBalancer  # Use LoadBalancer for Minikube tunnel
  port: 8000
  targetPort: 8000

# Persistence
persistence:
  enabled: true
  size: 1Gi
  storageClass: ""  # Empty uses default (standard for Minikube)
  accessMode: ReadWriteOnce

# Ingress configuration
ingress:
  enabled: false  # Optional, disable by default
  className: nginx
  hosts:
    - host: todo-app.local
      paths:
        - path: /
          pathType: Prefix
  tls: []

# Health checks
livenessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10
  timeoutSeconds: 5
  failureThreshold: 3

readinessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 5
  timeoutSeconds: 3
  failureThreshold: 3
```

**Benefits**:
- **Override Hierarchy**: values-dev.yaml can selectively override nested values
- **Documentation**: Comments explain each configuration option
- **Defaults**: All values have sensible defaults for local development

### Template Best Practices

**Decision**: Use Go template functions for dynamic configuration

**Helper Functions (_helpers.tpl)**:
```yaml
{{/*
Expand the name of the chart.
*/}}
{{- define "todo-app.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "todo-app.labels" -}}
helm.sh/chart: {{ include "todo-app.chart" . }}
{{ include "todo-app.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "todo-app.selectorLabels" -}}
app.kubernetes.io/name: {{ include "todo-app.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}
```

**Conditional Resource Creation**:
```yaml
{{- if .Values.ingress.enabled -}}
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: {{ include "todo-app.fullname" . }}
  labels:
    {{- include "todo-app.labels" . | nindent 4 }}
spec:
  # ... ingress spec
{{- end }}
```

**Alternatives Considered**:
1. **Kustomize**
   - **Rejected**: Less flexible for parameterization, requires multiple overlay directories
   - **Better for**: Environments where Helm is not available

2. **Plain YAML with sed/envsubst**
   - **Rejected**: Fragile, error-prone, no validation
   - **Risk**: Breaking manifests with regex replacements

---

## 3. Kubernetes Manifest Patterns

### Decision: Deployment with Rolling Update Strategy

**Deployment Strategy**:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: todo-app
spec:
  replicas: 1  # SQLite constraint
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0     # Ensure at least 1 pod always running
      maxSurge: 1           # Allow 1 extra pod during update
  selector:
    matchLabels:
      app: todo-app
  template:
    metadata:
      labels:
        app: todo-app
    spec:
      securityContext:
        fsGroup: 1000        # Grant group access to volume
      containers:
      - name: todo-app
        image: todo-app:latest
        imagePullPolicy: IfNotPresent  # Use local image in Minikube
        ports:
        - containerPort: 8000
          protocol: TCP
        envFrom:
        - configMapRef:
            name: todo-app-config
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: todo-app-secret
              key: openai-api-key
        resources:
          requests:
            cpu: 250m
            memory: 512Mi
          limits:
            cpu: 1000m
            memory: 1Gi
        volumeMounts:
        - name: data
          mountPath: /app/data
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
        securityContext:
          runAsUser: 1000
          runAsNonRoot: true
          readOnlyRootFilesystem: false  # FastAPI needs write access for logs
          allowPrivilegeEscalation: false
      volumes:
      - name: data
        persistentVolumeClaim:
          claimName: todo-app-pvc
```

**Rationale**:
- **Rolling Update**: Zero-downtime deployments (important for production-like testing)
- **maxUnavailable: 0**: Ensures application remains available during updates
- **Resource Limits**: Prevents resource exhaustion, enables proper scheduling
- **Security Context**: Non-root execution, prevents privilege escalation
- **Health Probes**: Liveness detects crashed containers, Readiness controls traffic routing

### Resource Sizing Best Practices

**Decision**: Conservative requests, generous limits

**Sizing Strategy**:
```yaml
resources:
  requests:
    cpu: 250m      # 25% of 1 core (minimum guaranteed)
    memory: 512Mi  # Minimum for FastAPI + OpenAI SDK
  limits:
    cpu: 1000m     # 1 full core (burst capacity)
    memory: 1Gi    # Double requests for headroom
```

**Rationale**:
- **Requests**: Scheduler uses this for placement, set conservatively to ensure scheduling
- **Limits**: Hard cap prevents runaway processes from affecting other pods
- **Ratio (2:1)**: Common pattern for web applications with variable load
- **Minikube Fit**: Allows 2-3 application pods on standard Minikube (2 CPU, 4GB RAM)

**Monitoring Approach**:
```bash
# Check actual resource usage
kubectl top pod -l app=todo-app

# If usage consistently near limits, increase
# If usage well below requests, decrease for efficiency
```

### ConfigMap and Secret Management

**Decision**: Separate ConfigMap (non-sensitive) and Secret (sensitive)

**ConfigMap Pattern**:
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: todo-app-config
data:
  CHATBOT_HOST: "0.0.0.0"
  CHATBOT_PORT: "8000"
  DATABASE_PATH: "/app/data/tasks.db"
  LOG_LEVEL: "INFO"
```

**Secret Pattern** (never commit actual secrets to Git):
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: todo-app-secret
type: Opaque
data:
  openai-api-key: <base64-encoded-key>  # Created manually or via Helm
```

**Best Practices**:
1. **Secrets from .env**: Create Secret from local .env file
   ```bash
   kubectl create secret generic todo-app-secret \
     --from-literal=openai-api-key="$OPENAI_API_KEY"
   ```

2. **Helm Values for Secrets**: Pass secrets at install time
   ```bash
   helm install todo-app ./helm/todo-app \
     --set openai.apiKey="$OPENAI_API_KEY"
   ```

3. **GitOps**: Use sealed-secrets or external-secrets operator for production

**Alternatives Considered**:
1. **Environment Variables in Deployment**
   - **Rejected**: Secrets visible in pod spec, violates security principle

2. **ConfigMap for Secrets**
   - **Rejected**: ConfigMaps not encrypted at rest, designed for non-sensitive data

### PersistentVolume Patterns for Minikube

**Decision**: PersistentVolumeClaim with dynamic provisioning

**PVC Specification**:
```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: todo-app-pvc
spec:
  accessModes:
    - ReadWriteOnce  # Single pod can mount (SQLite requirement)
  resources:
    requests:
      storage: 1Gi
  storageClassName: standard  # Minikube default (hostPath)
```

**Minikube Storage Architecture**:
- **StorageClass: standard**: Uses hostPath provisioner
- **Location**: /tmp/hostpath-provisioner/ on Minikube VM
- **Persistence**: Survives pod restarts, lost on Minikube deletion
- **Backup Strategy**: Not required for local development

**Alternatives Considered**:
1. **hostPath Volume (direct)**
   - **Rejected**: Not portable, requires specific node paths
   - **Risk**: Data loss if pod scheduled to different node

2. **emptyDir Volume**
   - **Rejected**: Data lost on pod restart, violates persistence requirement
   - **Use case**: Temporary scratch space, not database storage

3. **NFS PersistentVolume**
   - **Rejected**: Over-engineered for local development, requires NFS server
   - **Better for**: Multi-node clusters with shared storage needs

---

## 4. kubectl-ai Integration Patterns

### Decision: AI-Assisted Generation with Human Validation

**Use Cases**:

1. **Manifest Generation**:
   ```bash
   kubectl-ai "Create a Deployment for a Python FastAPI app with 512Mi memory, health checks on /health, and a PersistentVolume for /app/data"
   ```
   - **Output**: Valid Deployment YAML with best practices applied
   - **Workflow**: Review → Edit → Apply

2. **Validation and Linting**:
   ```bash
   kubectl-ai "Validate this Helm chart and suggest improvements" < helm/todo-app/templates/deployment.yaml
   ```
   - **Checks**: Resource limits, security contexts, label consistency, probe configuration
   - **Output**: Recommendations with rationale

3. **Troubleshooting**:
   ```bash
   kubectl-ai "Why is my pod in CrashLoopBackOff?" --context $(kubectl config current-context)
   ```
   - **Analysis**: Examines pod logs, events, manifest for common issues
   - **Output**: Probable causes and remediation steps

### Prompt Engineering Best Practices

**Decision**: Structured prompts with context

**Effective Prompts**:
- ✅ "Create a Deployment for Python 3.13 FastAPI app, 1 replica, port 8000, memory limit 1Gi, health check /health"
- ❌ "Make a deployment"

**Template Pattern**:
```
Create a [ResourceType] for [ApplicationDescription] with:
- [Specific Requirement 1]
- [Specific Requirement 2]
- [Specific Requirement 3]
Following Kubernetes best practices for [UseCase]
```

**Validation Workflow**:
```bash
#!/bin/bash
# validate-manifests.sh
for file in deployment/helm/todo-app/templates/*.yaml; do
  echo "Validating $file..."
  kubectl-ai "Review this Kubernetes manifest for security issues and best practices" < "$file"
done
```

**Alternatives Considered**:
1. **Manual YAML writing**
   - **Retained as option**: kubectl-ai enhances but doesn't replace manual creation
   - **Benefit**: Full control, no AI dependency

2. **Helm chart generators (helm create)**
   - **Complementary**: Use helm create for structure, kubectl-ai for content
   - **Workflow**: Generate → AI review → Manual refinement

---

## 5. kagent MCP Integration

### Decision: MCP Server for Kubernetes Operations

**Architecture**:
```
User (Natural Language)
  → kagent Client
    → MCP Protocol
      → Kubernetes MCP Server
        → kubectl/Kubernetes API
          → Cluster Operations
```

**Configuration** (kagent/config.yaml):
```yaml
mcp:
  servers:
    kubernetes:
      url: "http://localhost:8080"  # MCP server endpoint
      auth:
        type: kubeconfig
        path: ~/.kube/config
        context: minikube  # Minikube context

operations:
  - name: list_pods
    description: "List all pods in a namespace"
    parameters:
      - namespace: default

  - name: scale_deployment
    description: "Scale a deployment to specified replicas"
    parameters:
      - deployment_name: required
      - replicas: required

  - name: get_logs
    description: "Retrieve logs from a pod"
    parameters:
      - pod_name: required
      - tail_lines: 100

natural_language:
  intent_mappings:
    - pattern: "show me (the|all)? pods"
      operation: list_pods
    - pattern: "scale (.+) to (\d+) replicas?"
      operation: scale_deployment
      extract: [deployment_name, replicas]
    - pattern: "logs (for|from) (.+)"
      operation: get_logs
      extract: [pod_name]
```

**Kubeconfig Setup**:
```bash
#!/bin/bash
# kubeconfig-setup.sh

# Ensure Minikube context exists
if ! kubectl config get-contexts minikube &>/dev/null; then
  echo "Error: Minikube context not found"
  exit 1
fi

# Set Minikube as current context
kubectl config use-context minikube

# Verify connectivity
kubectl cluster-info

echo "kagent ready to connect to Minikube"
```

### Natural Language Command Patterns

**Decision**: Intent-based command recognition

**Common Patterns**:

1. **Deployment Status**:
   - "What pods are running?"
   - "Show me the todo-app deployment"
   - "Is the application healthy?"

2. **Scaling** (Note: Limited to 1 replica for SQLite):
   - "How many replicas does todo-app have?"
   - "Describe the todo-app deployment"

3. **Logs and Debugging**:
   - "Show logs for todo-app"
   - "Why is the pod failing?"
   - "What events happened recently?"

4. **Configuration**:
   - "What's the value of OPENAI_API_KEY?" (from Secret)
   - "Show me the ConfigMap for todo-app"
   - "What environment variables are set?"

**Example Workflow**:
```bash
# User asks: "Is the todo-app running?"
# kagent translates to:
kubectl get pods -l app=todo-app -o json

# kagent interprets response:
# "Yes, todo-app has 1 pod running with status: Ready"
```

**Error Diagnostics**:
```bash
# User asks: "Why is my pod crashing?"
# kagent executes:
1. kubectl describe pod <pod-name>
2. kubectl logs <pod-name> --tail=50
3. kubectl get events --field-selector involvedObject.name=<pod-name>

# kagent analyzes and responds:
# "The pod is crashing because OPENAI_API_KEY environment variable is not set.
#  Check that the Secret 'todo-app-secret' exists and contains 'openai-api-key'."
```

**Alternatives Considered**:
1. **Direct kubectl commands**
   - **Retained**: kagent complements, doesn't replace kubectl
   - **Use case**: Power users prefer explicit commands

2. **Kubernetes Dashboard**
   - **Complementary**: Visual interface for exploration
   - **Limitation**: No automation, requires manual clicking

3. **k9s (Terminal UI)**
   - **Complementary**: Excellent for navigation and monitoring
   - **Use case**: Interactive debugging, not automation

---

## Summary of Technology Decisions

| Technology | Decision | Key Benefit |
|------------|----------|-------------|
| **Docker Base Image** | python:3.13-slim (multi-stage) | Balance of size (~150MB) and compatibility |
| **Container User** | Non-root (UID 1000) | Security best practice, prevents privilege escalation |
| **Helm Chart Structure** | Standard layout with _helpers.tpl | Compatibility with Helm ecosystem |
| **values.yaml Organization** | Hierarchical with sensible defaults | Easy override, clear documentation |
| **Deployment Strategy** | RollingUpdate with maxUnavailable=0 | Zero-downtime updates |
| **Resource Sizing** | 250m/512Mi requests, 1000m/1Gi limits | Conservative scheduling, burst capacity |
| **Configuration Management** | ConfigMap (non-sensitive) + Secret (sensitive) | Security compliance, separation of concerns |
| **Persistence** | PVC with dynamic provisioning (standard StorageClass) | Survives pod restarts, Minikube-native |
| **kubectl-ai Workflow** | Generate → Validate → Apply | AI-assisted with human oversight |
| **kagent Architecture** | MCP server with intent recognition | Natural language Kubernetes operations |

---

## Implementation Priorities

**Phase 1 (Must Have - P1)**:
1. Docker multi-stage build with security context
2. Helm chart with Deployment, Service, ConfigMap, Secret, PVC
3. Resource limits and health probes
4. Automated build-deploy scripts

**Phase 2 (Should Have - P2)**:
1. kubectl-ai validation workflows
2. kagent MCP configuration and commands
3. Ingress for hostname-based access
4. Comprehensive deployment documentation

**Phase 3 (Nice to Have - P3)**:
1. Helm chart tests
2. CI/CD integration examples
3. Monitoring and observability setup
4. Migration guide to cloud Kubernetes

---

**Research Complete**: All technology decisions documented with rationale and alternatives. Ready to proceed to Phase 1 (Design & Contracts).
