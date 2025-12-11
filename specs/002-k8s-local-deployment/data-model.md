# Kubernetes Resource Data Model

**Feature**: 002-k8s-local-deployment
**Date**: 2025-12-11
**Purpose**: Document Kubernetes resources, relationships, and Helm parameterization for the AI Todo App deployment

---

## Resource Overview

The deployment consists of 6 core Kubernetes resources that work together to provide a containerized, persistent, and accessible Todo application:

| Resource | Purpose | Required | Parameterized |
|----------|---------|----------|---------------|
| **Deployment** | Manages application pods with desired state | ✅ Yes | ✅ Yes |
| **Service** | Exposes application via stable network endpoint | ✅ Yes | ✅ Yes |
| **ConfigMap** | Stores non-sensitive configuration | ✅ Yes | ✅ Yes |
| **Secret** | Stores sensitive credentials (OpenAI API key) | ✅ Yes | ✅ Yes |
| **PersistentVolumeClaim** | Requests storage for SQLite database | ✅ Yes | ✅ Yes |
| **Ingress** | Provides hostname-based external access | ❌ Optional | ✅ Yes |

---

## 1. Deployment Resource

**Purpose**: Orchestrates the application pods, manages rolling updates, and ensures desired replica count

### Data Model

```yaml
metadata:
  name: string                    # Generated from Helm chart name
  labels: map[string]string       # Standard Kubernetes labels (app, version, component)

spec:
  replicas: int                   # Number of pod instances (fixed at 1 for SQLite)
  strategy:
    type: RollingUpdate           # Update strategy
    rollingUpdate:
      maxUnavailable: int         # Minimum pods during update (0)
      maxSurge: int               # Extra pods during update (1)
  selector:
    matchLabels: map[string]string  # Pod selector (app, instance)
  template:
    metadata:
      labels: map[string]string   # Pod labels (must match selector)
    spec:
      securityContext:
        fsGroup: int              # Group ID for volume access (1000)
      containers:
      - name: string              # Container name (todo-app)
        image: string             # Docker image reference
        imagePullPolicy: string   # IfNotPresent (local Minikube)
        ports:
        - containerPort: int      # Application port (8000)
          protocol: TCP
        envFrom:
        - configMapRef:
            name: string          # ConfigMap reference
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: string        # Secret reference
              key: string         # Secret key (openai-api-key)
        resources:
          requests:
            cpu: string           # Minimum CPU (250m)
            memory: string        # Minimum memory (512Mi)
          limits:
            cpu: string           # Maximum CPU (1000m)
            memory: string        # Maximum memory (1Gi)
        volumeMounts:
        - name: string            # Volume name
          mountPath: string       # Mount path (/app/data)
        livenessProbe:
          httpGet:
            path: string          # Health check path (/health)
            port: int             # Health check port (8000)
          initialDelaySeconds: int  # Wait before first check (30)
          periodSeconds: int        # Check interval (10)
          timeoutSeconds: int       # Timeout (5)
          failureThreshold: int     # Failures before restart (3)
        readinessProbe:
          httpGet:
            path: string          # Readiness path (/health)
            port: int             # Readiness port (8000)
          initialDelaySeconds: int  # Wait before first check (5)
          periodSeconds: int        # Check interval (5)
          timeoutSeconds: int       # Timeout (3)
          failureThreshold: int     # Failures before unready (3)
        securityContext:
          runAsUser: int          # User ID (1000)
          runAsNonRoot: bool      # Enforce non-root (true)
          readOnlyRootFilesystem: bool  # Read-only root (false for FastAPI)
          allowPrivilegeEscalation: bool  # Prevent escalation (false)
      volumes:
      - name: string              # Volume name (data)
        persistentVolumeClaim:
          claimName: string       # PVC reference
```

### Helm Parameterization

| Parameter | values.yaml Path | Default | Description |
|-----------|------------------|---------|-------------|
| Replica Count | `replicaCount` | `1` | Number of pods (fixed for SQLite) |
| Image Repository | `image.repository` | `todo-app` | Docker image name |
| Image Tag | `image.tag` | `latest` | Docker image tag |
| Image Pull Policy | `image.pullPolicy` | `IfNotPresent` | When to pull image |
| CPU Request | `resources.requests.cpu` | `250m` | Minimum CPU guaranteed |
| Memory Request | `resources.requests.memory` | `512Mi` | Minimum memory guaranteed |
| CPU Limit | `resources.limits.cpu` | `1000m` | Maximum CPU allowed |
| Memory Limit | `resources.limits.memory` | `1Gi` | Maximum memory allowed |
| Liveness Initial Delay | `livenessProbe.initialDelaySeconds` | `30` | Startup time before liveness checks |
| Readiness Initial Delay | `readinessProbe.initialDelaySeconds` | `5` | Startup time before readiness checks |

### Relationships

- **References**: ConfigMap (env vars), Secret (API key), PVC (data volume)
- **Creates**: Pods with application containers
- **Selected By**: Service (via label selector)

---

## 2. Service Resource

**Purpose**: Provides a stable network endpoint for accessing application pods

### Data Model

```yaml
metadata:
  name: string                    # Generated from Helm chart name
  labels: map[string]string       # Standard labels

spec:
  type: string                    # Service type (LoadBalancer for Minikube)
  selector: map[string]string     # Pod selector (must match Deployment labels)
  ports:
  - name: string                  # Port name (http)
    protocol: TCP
    port: int                     # Service port (8000)
    targetPort: int               # Pod port (8000)
```

### Helm Parameterization

| Parameter | values.yaml Path | Default | Description |
|-----------|------------------|---------|-------------|
| Service Type | `service.type` | `LoadBalancer` | Service type (LoadBalancer for local access) |
| Service Port | `service.port` | `8000` | External port |
| Target Port | `service.targetPort` | `8000` | Pod port |

### Relationships

- **Selects**: Deployment pods (via labels)
- **Routed By**: Ingress (if enabled)

---

## 3. ConfigMap Resource

**Purpose**: Stores non-sensitive application configuration

### Data Model

```yaml
metadata:
  name: string                    # Generated from Helm chart name
  labels: map[string]string       # Standard labels

data:
  CHATBOT_HOST: string            # Server bind address (0.0.0.0)
  CHATBOT_PORT: string            # Server port (8000)
  DATABASE_PATH: string           # SQLite database path (/app/data/tasks.db)
  LOG_LEVEL: string               # Logging level (INFO)
```

### Helm Parameterization

| Parameter | values.yaml Path | Default | Description |
|-----------|------------------|---------|-------------|
| Host | `app.host` | `0.0.0.0` | Server bind address |
| Port | `app.port` | `8000` | Server port |
| Database Path | `app.databasePath` | `/app/data/tasks.db` | SQLite database location |
| Log Level | `app.logLevel` | `INFO` | Logging verbosity |

### Relationships

- **Consumed By**: Deployment (via envFrom)

---

## 4. Secret Resource

**Purpose**: Stores sensitive credentials securely

### Data Model

```yaml
metadata:
  name: string                    # Generated from Helm chart name
  labels: map[string]string       # Standard labels

type: Opaque

data:
  openai-api-key: string          # Base64-encoded OpenAI API key
```

### Helm Parameterization

| Parameter | values.yaml Path | Default | Description |
|-----------|------------------|---------|-------------|
| Existing Secret | `openai.existingSecret` | `""` | Name of existing secret (empty to create new) |
| API Key (install-time) | `openai.apiKey` | N/A | Passed via `--set` flag at install time |

### Creation Methods

1. **Via Helm** (install-time):
   ```bash
   helm install todo-app ./helm/todo-app \
     --set openai.apiKey="$OPENAI_API_KEY"
   ```

2. **Manually** (pre-install):
   ```bash
   kubectl create secret generic todo-app-secret \
     --from-literal=openai-api-key="$OPENAI_API_KEY"

   helm install todo-app ./helm/todo-app \
     --set openai.existingSecret=todo-app-secret
   ```

### Relationships

- **Consumed By**: Deployment (via env.valueFrom.secretKeyRef)

---

## 5. PersistentVolumeClaim Resource

**Purpose**: Requests persistent storage for SQLite database

### Data Model

```yaml
metadata:
  name: string                    # Generated from Helm chart name
  labels: map[string]string       # Standard labels

spec:
  accessModes:
  - ReadWriteOnce                 # Single pod can mount (SQLite requirement)
  resources:
    requests:
      storage: string             # Storage size (1Gi)
  storageClassName: string        # Storage class (standard for Minikube)
```

### Helm Parameterization

| Parameter | values.yaml Path | Default | Description |
|-----------|------------------|---------|-------------|
| Enabled | `persistence.enabled` | `true` | Enable persistent storage |
| Size | `persistence.size` | `1Gi` | Storage size |
| Storage Class | `persistence.storageClass` | `""` | Storage class (empty uses default) |
| Access Mode | `persistence.accessMode` | `ReadWriteOnce` | Access mode |

### Storage Behavior

**Minikube**:
- **StorageClass**: `standard` (hostPath provisioner)
- **Location**: `/tmp/hostpath-provisioner/` on Minikube VM
- **Persistence**: Survives pod restarts and Helm upgrades
- **Destruction**: Data lost when PVC deleted or Minikube cluster destroyed

**Conditional Creation**:
```yaml
{{- if .Values.persistence.enabled }}
# PVC created
{{- else }}
# Use emptyDir volume (data lost on pod restart)
{{- end }}
```

### Relationships

- **Mounted By**: Deployment pods (via volumeMounts)
- **Provisioned By**: StorageClass controller

---

## 6. Ingress Resource (Optional)

**Purpose**: Provides hostname-based external access (alternative to LoadBalancer)

### Data Model

```yaml
metadata:
  name: string                    # Generated from Helm chart name
  labels: map[string]string       # Standard labels
  annotations: map[string]string  # Ingress controller annotations

spec:
  ingressClassName: string        # Ingress controller class (nginx)
  rules:
  - host: string                  # Hostname (todo-app.local)
    http:
      paths:
      - path: string              # URL path (/)
        pathType: string          # Path match type (Prefix)
        backend:
          service:
            name: string          # Service reference
            port:
              number: int         # Service port (8000)
  tls:                            # Optional TLS configuration
  - hosts:
    - string                      # TLS hostname
    secretName: string            # TLS secret reference
```

### Helm Parameterization

| Parameter | values.yaml Path | Default | Description |
|-----------|------------------|---------|-------------|
| Enabled | `ingress.enabled` | `false` | Enable Ingress (disabled by default) |
| Class Name | `ingress.className` | `nginx` | Ingress controller class |
| Hostname | `ingress.hosts[0].host` | `todo-app.local` | Access hostname |
| Path | `ingress.hosts[0].paths[0].path` | `/` | URL path |
| TLS Enabled | `ingress.tls` | `[]` | TLS configuration (empty by default) |

### Enabling Ingress

**Minikube Setup**:
```bash
# Enable Ingress addon
minikube addons enable ingress

# Add hostname to /etc/hosts
echo "$(minikube ip) todo-app.local" | sudo tee -a /etc/hosts

# Install with Ingress enabled
helm install todo-app ./helm/todo-app \
  --set ingress.enabled=true

# Access application
curl http://todo-app.local
```

### Relationships

- **Routes To**: Service
- **Managed By**: Ingress Controller (nginx)

---

## Resource Relationship Diagram

```
┌────────────────────────────────────────────────────────────┐
│                         Ingress                            │
│                    (Optional, hostname routing)            │
└──────────────────────────┬─────────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────────┐
│                         Service                            │
│                  (type: LoadBalancer, port: 8000)          │
│                  selector: app=todo-app                    │
└──────────────────────────┬─────────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────────┐
│                       Deployment                           │
│                    (replicas: 1)                           │
│                                                            │
│  ┌──────────────────────────────────────────────────┐     │
│  │                  Pod Template                    │     │
│  │                                                  │     │
│  │  Container: todo-app                             │     │
│  │  ├─ image: todo-app:latest                       │     │
│  │  ├─ port: 8000                                   │     │
│  │  ├─ envFrom: ConfigMap ◄─────────────────┐       │     │
│  │  ├─ env: OPENAI_API_KEY from Secret ◄────┼──┐    │     │
│  │  ├─ volumeMount: /app/data from PVC ◄────┼──┼─┐  │     │
│  │  ├─ resources: 250m/512Mi ⇄ 1000m/1Gi    │  │ │  │     │
│  │  ├─ livenessProbe: /health                 │  │ │  │     │
│  │  ├─ readinessProbe: /health                │  │ │  │     │
│  │  └─ securityContext: runAsUser=1000        │  │ │  │     │
│  └──────────────────────────────────────────────────┘     │
└────────────────────────────────────────────────────────────┘
                           │                    │  │ │
           ┌───────────────┴────────┬───────────┘  │ │
           │                        │              │ │
           ▼                        ▼              │ │
┌──────────────────────┐  ┌──────────────────────┐ │ │
│     ConfigMap        │  │       Secret         │ │ │
│                      │  │                      │ │ │
│ CHATBOT_HOST=0.0.0.0 │  │ openai-api-key:      │ │ │
│ CHATBOT_PORT=8000    │  │   <base64-encoded>   │ │ │
│ DATABASE_PATH=/app/  │  └──────────────────────┘ │ │
│   data/tasks.db      │                           │ │
│ LOG_LEVEL=INFO       │                           │ │
└──────────────────────┘                           │ │
                                                   │ │
                                                   ▼ │
                                     ┌──────────────────────┐
                                     │ PersistentVolumeClaim│
                                     │                      │
                                     │ storage: 1Gi         │
                                     │ accessMode:          │
                                     │   ReadWriteOnce      │
                                     │ storageClass:        │
                                     │   standard           │
                                     └──────────────────────┘
```

---

## Helm Template Variables Reference

### Common Variables

```yaml
# Generated from Release and Chart
{{ .Release.Name }}                # Helm release name (e.g., "todo-app")
{{ .Chart.Name }}                  # Chart name (e.g., "todo-app")
{{ .Chart.Version }}               # Chart version (e.g., "0.1.0")
{{ .Chart.AppVersion }}            # App version (e.g., "1.0.0")

# Generated via helpers
{{ include "todo-app.name" . }}           # Chart name
{{ include "todo-app.fullname" . }}       # Release-chart name
{{ include "todo-app.labels" . }}         # Standard labels
{{ include "todo-app.selectorLabels" . }} # Selector labels
```

### Parameterized Values

```yaml
# Image configuration
{{ .Values.image.repository }}            # Docker image name
{{ .Values.image.tag }}                   # Docker image tag
{{ .Values.image.pullPolicy }}            # Image pull policy

# Replica and resources
{{ .Values.replicaCount }}                # Number of replicas
{{ .Values.resources.requests.cpu }}      # CPU request
{{ .Values.resources.requests.memory }}   # Memory request
{{ .Values.resources.limits.cpu }}        # CPU limit
{{ .Values.resources.limits.memory }}     # Memory limit

# Application configuration
{{ .Values.app.host }}                    # Server host
{{ .Values.app.port }}                    # Server port
{{ .Values.app.databasePath }}            # Database path
{{ .Values.app.logLevel }}                # Log level

# Service configuration
{{ .Values.service.type }}                # Service type
{{ .Values.service.port }}                # Service port
{{ .Values.service.targetPort }}          # Target port

# Persistence
{{ .Values.persistence.enabled }}         # Enable persistence
{{ .Values.persistence.size }}            # Storage size
{{ .Values.persistence.storageClass }}    # Storage class
{{ .Values.persistence.accessMode }}      # Access mode

# Ingress
{{ .Values.ingress.enabled }}             # Enable Ingress
{{ .Values.ingress.className }}           # Ingress class
{{ .Values.ingress.hosts }}               # Ingress hosts

# Health checks
{{ .Values.livenessProbe.* }}             # Liveness probe config
{{ .Values.readinessProbe.* }}            # Readiness probe config
```

### Conditional Logic Examples

```yaml
# Conditional resource creation
{{- if .Values.ingress.enabled }}
apiVersion: networking.k8s.io/v1
kind: Ingress
# ... Ingress spec
{{- end }}

# Conditional field inclusion
{{- if .Values.persistence.storageClass }}
storageClassName: {{ .Values.persistence.storageClass }}
{{- end }}

# Conditional secret creation
{{- if not .Values.openai.existingSecret }}
apiVersion: v1
kind: Secret
# ... create new secret
{{- end }}

# Use existing secret vs create new
{{- if .Values.openai.existingSecret }}
secretKeyRef:
  name: {{ .Values.openai.existingSecret }}
{{- else }}
secretKeyRef:
  name: {{ include "todo-app.fullname" . }}-secret
{{- end }}
```

---

## Summary

This data model defines 6 Kubernetes resources with clear relationships and Helm parameterization:

1. **Deployment**: Core application orchestration (20+ parameterized fields)
2. **Service**: Stable network endpoint (3 parameterized fields)
3. **ConfigMap**: Non-sensitive configuration (4 configuration keys)
4. **Secret**: Sensitive credentials (1 key, 2 creation methods)
5. **PersistentVolumeClaim**: Persistent storage (4 parameterized fields)
6. **Ingress**: Optional hostname routing (5+ parameterized fields)

All resources are fully parameterized via Helm values.yaml, enabling flexible deployments across different environments with minimal changes.

**Next Steps**:
1. Create example Kubernetes manifests in `contracts/` directory
2. Develop Helm chart templates based on this data model
3. Write quickstart guide for deployment workflow
