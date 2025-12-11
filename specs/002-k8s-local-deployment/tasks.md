# Tasks: Local Kubernetes Deployment for AI Todo App

**Feature**: 002-k8s-local-deployment
**Input**: Design documents from `/specs/002-k8s-local-deployment/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md (all complete)

**Tests**: Not explicitly requested in specification - focusing on implementation and manual validation

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story. P1 stories (US1, US4, US5) are combined as they form the core deployment infrastructure.

## Format: `- [ ] [ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, etc.)
- File paths are absolute from repository root

---

## Phase 1: Setup (Project Initialization)

**Purpose**: Create directory structure and initialize deployment infrastructure

- [ ] T001 Create deployment/ directory structure: docker/, helm/todo-app/, kubectl-ai/, kagent/, scripts/
- [ ] T002 Create deployment/helm/todo-app/templates/ directory for Kubernetes manifest templates
- [ ] T003 Create deployment/kubectl-ai/ subdirectories: prompts/, workflows/
- [ ] T004 Create deployment/kagent/ subdirectories: commands/
- [ ] T005 Verify existing application structure (src/, data/) is compatible with containerization

---

## Phase 2: Foundational (Docker Containerization - Blocking Prerequisites)

**Purpose**: Core containerization infrastructure that MUST be complete before Kubernetes deployment

**⚠️ CRITICAL**: No Kubernetes deployment can occur until Docker image is built and tested

### User Story 1, 4, 5 Foundation: Docker Image

- [ ] T006 [US1] Create deployment/docker/Dockerfile with multi-stage build (builder + runtime stages)
- [ ] T007 [US1] Configure Dockerfile Stage 1 (builder): python:3.13-slim base, copy requirements-chatbot.txt, run pip install
- [ ] T008 [US1] Configure Dockerfile Stage 2 (runtime): python:3.13-slim, copy dependencies from builder, copy src/ code
- [ ] T009 [US1] Add non-root user (UID 1000, username: todouser) to Dockerfile for security
- [ ] T010 [US1] Add HEALTHCHECK directive in Dockerfile: HTTP GET /health endpoint, 30s interval
- [ ] T011 [US1] Set Dockerfile EXPOSE 8000 and CMD ["python", "-m", "uvicorn", "src.chatkit.server:app", "--host", "0.0.0.0", "--port", "8000"]
- [ ] T012 [P] [US1] Create deployment/docker/.dockerignore with exclusions: .git, .env, data/, tests/, *.md, __pycache__
- [ ] T013 [US1] Build Docker image locally: docker build -f deployment/docker/Dockerfile -t todo-app:latest .
- [ ] T014 [US1] Test Docker container locally: docker run --env-file .env -p 8000:8000 todo-app:latest
- [ ] T015 [US1] Verify health endpoint responds: curl http://localhost:8000/health
- [ ] T016 [US1] Verify application UI accessible: http://localhost:8000/chatkit

**Checkpoint**: Docker image builds successfully, runs locally, health check passes - Helm chart development can begin

---

## Phase 3: User Stories 1, 4, 5 - Kubernetes Deployment Infrastructure (Priority: P1) 🎯 MVP

**Goal**: Deploy containerized Todo application to local Minikube using Helm with full persistence and accessibility

**Combined Stories**:
- US1: Containerized Application Deployment
- US4: Helm-Based Deployment Templates
- US5: Local Development Workflow with Minikube

**Independent Test**: Build Docker image → Start Minikube → Deploy via Helm → Access application at LoadBalancer IP → Create task → Restart pod → Verify task persists

### Helm Chart Structure (US4)

- [ ] T017 [P] [US4] Create deployment/helm/todo-app/Chart.yaml with metadata: name, version 0.1.0, appVersion 1.0.0, description
- [ ] T018 [P] [US4] Create deployment/helm/todo-app/.helmignore with exclusions: *.md, .git, tests/
- [ ] T019 [US4] Create deployment/helm/todo-app/values.yaml with default configuration (see values.yaml structure below)
- [ ] T020 [P] [US4] Create deployment/helm/todo-app/values-dev.yaml with Minikube-specific overrides: image.pullPolicy=IfNotPresent

### Helm Template Helpers (US4)

- [ ] T021 [US4] Create deployment/helm/todo-app/templates/_helpers.tpl with named templates: todo-app.name, todo-app.fullname, todo-app.labels, todo-app.selectorLabels

### Kubernetes Resource Templates (US4, US1)

- [ ] T022 [P] [US4] Create deployment/helm/todo-app/templates/configmap.yaml: ConfigMap with CHATBOT_HOST, CHATBOT_PORT, DATABASE_PATH, LOG_LEVEL from values
- [ ] T023 [P] [US4] Create deployment/helm/todo-app/templates/secret.yaml: Conditional Secret creation (only if .Values.openai.existingSecret is empty), base64-encoded apiKey
- [ ] T024 [P] [US4] Create deployment/helm/todo-app/templates/pvc.yaml: Conditional PVC creation (if .Values.persistence.enabled), 1Gi storage, ReadWriteOnce, standard StorageClass
- [ ] T025 [US4] Create deployment/helm/todo-app/templates/deployment.yaml: Deployment with 1 replica, Recreate strategy (SQLite constraint)
- [ ] T026 [US4] Configure Deployment template: container spec with image from values, port 8000, envFrom ConfigMap, env OPENAI_API_KEY from Secret
- [ ] T027 [US4] Add Deployment template: volumeMounts (/app/data from PVC), securityContext (runAsUser 1000, runAsNonRoot, fsGroup 1000)
- [ ] T028 [US4] Add Deployment template: resource requests (250m CPU, 512Mi memory), limits (1000m CPU, 1Gi memory)
- [ ] T029 [US4] Add Deployment template: livenessProbe (httpGet /health, 30s initialDelay, 10s period), readinessProbe (httpGet /health, 5s initialDelay, 5s period)
- [ ] T030 [P] [US4] Create deployment/helm/todo-app/templates/service.yaml: Service type LoadBalancer, port 8000, selector matching Deployment labels
- [ ] T031 [P] [US4] Create deployment/helm/todo-app/templates/ingress.yaml: Conditional Ingress (if .Values.ingress.enabled), hostname todo-app.local, nginx ingressClassName
- [ ] T032 [P] [US4] Create deployment/helm/todo-app/templates/NOTES.txt: Post-installation instructions for accessing application

### Minikube Automation Scripts (US5, US1)

- [ ] T033 [P] [US5] Create deployment/scripts/setup-minikube.sh: Start Minikube with --cpus=2 --memory=4096 --driver=docker, enable ingress and metrics-server addons
- [ ] T034 [P] [US5] Create deployment/scripts/build-and-load.sh: Build Docker image and load to Minikube with minikube image load todo-app:latest
- [ ] T035 [US5] Create deployment/scripts/deploy.sh: End-to-end deployment (setup Minikube, build/load image, create Secret, helm install, wait for ready)
- [ ] T036 [P] [US5] Create deployment/scripts/validate-deployment.sh: Check pod status, test health endpoint, verify PVC bound, check service endpoints
- [ ] T037 [P] [US5] Create deployment/scripts/cleanup.sh: Helm uninstall, delete Secret, optionally stop/delete Minikube
- [ ] T038 [P] [US5] Make all scripts executable: chmod +x deployment/scripts/*.sh

### Deployment Execution (US1, US5)

- [ ] T039 [US5] Run deployment/scripts/setup-minikube.sh to start Minikube cluster
- [ ] T040 [US5] Verify Minikube status: minikube status, kubectl cluster-info
- [ ] T041 [US5] Build and load Docker image: ./deployment/scripts/build-and-load.sh
- [ ] T042 [US5] Verify image loaded: minikube image ls | grep todo-app
- [ ] T043 [US1] Create Kubernetes Secret manually: kubectl create secret generic todo-app-secret --from-literal=openai-api-key="$OPENAI_API_KEY"
- [ ] T044 [US4] Validate Helm chart: helm lint deployment/helm/todo-app
- [ ] T045 [US4] Install Helm release: helm install todo-app ./deployment/helm/todo-app --set openai.existingSecret=todo-app-secret
- [ ] T046 [US1] Wait for deployment ready: kubectl wait --for=condition=available --timeout=90s deployment/todo-app
- [ ] T047 [US1] Verify pod status: kubectl get pods -l app=todo-app
- [ ] T048 [US1] Check pod logs: kubectl logs -l app=todo-app --tail=50
- [ ] T049 [US5] Start Minikube tunnel for LoadBalancer access: minikube tunnel (run in background terminal)
- [ ] T050 [US1] Get service external IP: kubectl get service todo-app
- [ ] T051 [US1] Access application health endpoint: curl http://<EXTERNAL-IP>:8000/health
- [ ] T052 [US1] Access application UI in browser: http://<EXTERNAL-IP>:8000/chatkit
- [ ] T053 [US1] Test persistence: Create a task via UI, delete pod, verify task persists after pod recreation
- [ ] T054 [US5] Run validation script: ./deployment/scripts/validate-deployment.sh

**Checkpoint**: Application deployed to Minikube, accessible via LoadBalancer, data persists across pod restarts - MVP COMPLETE! 🎯

---

## Phase 4: User Story 2 - AI-Assisted Configuration Management (Priority: P2)

**Goal**: Enable kubectl-ai integration for AI-assisted Kubernetes manifest generation and validation

**Independent Test**: Use kubectl-ai to generate a Deployment manifest, validate existing Helm templates, and suggest optimizations

### kubectl-ai Prompts and Workflows (US2)

- [ ] T055 [P] [US2] Create deployment/kubectl-ai/prompts/generate-deployment.txt: Sample prompt for generating Deployment manifest with FastAPI app requirements
- [ ] T056 [P] [US2] Create deployment/kubectl-ai/prompts/validate-helm.txt: Sample prompt for validating Helm templates against best practices
- [ ] T057 [P] [US2] Create deployment/kubectl-ai/prompts/optimize-resources.txt: Sample prompt for suggesting resource optimization
- [ ] T058 [US2] Create deployment/kubectl-ai/workflows/validate-manifests.sh: Script to validate all Helm-generated manifests with kubectl-ai
- [ ] T059 [US2] Document kubectl-ai usage in deployment/kubectl-ai/README.md: Installation, usage patterns, example commands
- [ ] T060 [US2] Test kubectl-ai generation: kubectl-ai create deployment using prompts/generate-deployment.txt
- [ ] T061 [US2] Test kubectl-ai validation: kubectl-ai validate using prompts/validate-helm.txt against templates/
- [ ] T062 [US2] Test kubectl-ai optimization: kubectl-ai suggest using prompts/optimize-resources.txt
- [ ] T063 [US2] Update quickstart.md with kubectl-ai integration section (Next Steps)

**Checkpoint**: kubectl-ai successfully generates and validates Kubernetes manifests for Todo App

---

## Phase 5: User Story 3 - MCP-Based Kubernetes Automation (Priority: P2)

**Goal**: Configure kagent for natural language Kubernetes operations

**Independent Test**: Use kagent to query pod status, scale deployment, and diagnose issues via natural language commands

### kagent MCP Configuration (US3)

- [ ] T064 [P] [US3] Create deployment/kagent/config.yaml: kagent MCP server configuration with kubeconfig path, default namespace
- [ ] T065 [P] [US3] Create deployment/kagent/kubeconfig-setup.sh: Script to configure kubeconfig for Minikube cluster access
- [ ] T066 [P] [US3] Create deployment/kagent/commands/list-pods.txt: Example command "What pods are running in the default namespace?"
- [ ] T067 [P] [US3] Create deployment/kagent/commands/scale-deployment.txt: Example command "Scale todo-app deployment to 1 replica"
- [ ] T068 [P] [US3] Create deployment/kagent/commands/diagnose-pod.txt: Example command "Why is the todo-app pod failing?"
- [ ] T069 [P] [US3] Create deployment/kagent/commands/get-logs.txt: Example command "Show me the logs for todo-app"
- [ ] T070 [US3] Document kagent setup in deployment/kagent/README.md: Installation, MCP configuration, example workflows
- [ ] T071 [US3] Run deployment/kagent/kubeconfig-setup.sh to configure cluster access
- [ ] T072 [US3] Test kagent command: "What pods are running?" (verify returns todo-app pod)
- [ ] T073 [US3] Test kagent command: "Show me the todo-app logs" (verify returns pod logs)
- [ ] T074 [US3] Test kagent command: "Why is the pod failing?" (test diagnostic capability)
- [ ] T075 [US3] Update quickstart.md with kagent integration section (Next Steps)

**Checkpoint**: kagent successfully executes natural language Kubernetes commands against Minikube cluster

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, testing, and finalization

- [ ] T076 [P] Update repository README.md with deployment overview, link to quickstart.md, prerequisites, quick start commands
- [ ] T077 [P] Create deployment/README.md: Comprehensive deployment guide with links to docker/, helm/, kubectl-ai/, kagent/ subdirectories
- [ ] T078 [P] Update .gitignore to exclude Minikube files: .minikube/, *.kubeconfig
- [ ] T079 [P] Create deployment/docker/docker-compose.yml: Optional local testing with Docker Compose (before Minikube)
- [ ] T080 Verify all scripts have proper error handling and exit codes
- [ ] T081 Test complete deployment workflow from scratch: cleanup.sh → deploy.sh → validate-deployment.sh
- [ ] T082 Document resource utilization benchmarks: measure actual CPU/memory usage during deployment
- [ ] T083 Create deployment/TROUBLESHOOTING.md: Common issues and solutions (ImagePullBackOff, PVC not binding, Secret missing, etc.)
- [ ] T084 Validate quickstart.md accuracy: Follow step-by-step guide and verify all commands work
- [ ] T085 Run Helm upgrade test: Change image tag, upgrade release, verify rolling update
- [ ] T086 Run Helm rollback test: helm rollback todo-app, verify previous version restored
- [ ] T087 Test cleanup and redeployment cycle: cleanup.sh → deploy.sh → verify application works
- [ ] T088 Update specs/002-k8s-local-deployment/plan.md with "Implementation Complete" status

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all Kubernetes work
- **Core Deployment (Phase 3)**: Depends on Foundational (Docker image built) - Delivers MVP
- **kubectl-ai (Phase 4)**: Depends on Phase 3 completion - Can run in parallel with Phase 5
- **kagent (Phase 5)**: Depends on Phase 3 completion - Can run in parallel with Phase 4
- **Polish (Phase 6)**: Depends on Phases 3, 4, 5 completion

### User Story Dependencies

- **User Stories 1, 4, 5 (P1 - Combined in Phase 3)**: Core infrastructure, must complete for MVP
  - US1 (Containerized Deployment) + US4 (Helm Templates) + US5 (Minikube Workflow) are tightly coupled
  - Delivers: Working application on Kubernetes with persistence

- **User Story 2 (P2 - Phase 4)**: kubectl-ai integration
  - Independent of US3, can run in parallel
  - Depends on Phase 3 (needs deployed application to validate)

- **User Story 3 (P2 - Phase 5)**: kagent automation
  - Independent of US2, can run in parallel
  - Depends on Phase 3 (needs deployed application to operate on)

### Within Each Phase

**Phase 2 (Foundational)**:
- T006-T012: Dockerfile creation and configuration (mostly sequential, T012 can be parallel)
- T013-T016: Build and test (sequential - build → test local → verify)

**Phase 3 (Core Deployment)**:
- T017-T020: Helm chart structure (all [P] parallel except T019 depends on Chart.yaml)
- T021: Helpers (depends on Chart.yaml)
- T022-T032: Kubernetes templates (mostly [P] parallel, T025-T029 sequential for Deployment)
- T033-T038: Scripts (all [P] parallel)
- T039-T054: Deployment execution (mostly sequential, some verification steps can be parallel)

**Phase 4 (kubectl-ai)**:
- T055-T059: File creation (all [P] parallel)
- T060-T063: Testing and documentation (sequential)

**Phase 5 (kagent)**:
- T064-T070: File creation (all [P] parallel)
- T071-T075: Testing and documentation (sequential)

**Phase 6 (Polish)**:
- T076-T079: Documentation (all [P] parallel)
- T080-T088: Testing and validation (sequential)

### Parallel Opportunities

- **Phase 1**: All tasks can run in quick succession (directory creation)
- **Phase 2**: T012 (.dockerignore) can run parallel with Dockerfile tasks
- **Phase 3**:
  - Helm structure files (T017, T018, T020) in parallel
  - Kubernetes templates (T022-T024, T030-T032) in parallel
  - Scripts (T033-T038) all in parallel
- **Phase 4 & 5**: Can run in parallel after Phase 3 completes
- **Phase 6**: Documentation tasks (T076-T079) in parallel

---

## Parallel Example: Phase 3 - Kubernetes Templates

```bash
# Launch all Kubernetes template creation together:
Task: "Create configmap.yaml template"
Task: "Create secret.yaml template"
Task: "Create pvc.yaml template"
Task: "Create service.yaml template"
Task: "Create ingress.yaml template"
Task: "Create NOTES.txt template"

# These can all be worked on simultaneously as they modify different files
```

---

## Implementation Strategy

### MVP First (Phase 1-3 Only)

1. Complete Phase 1: Setup (5 tasks, ~5 minutes)
2. Complete Phase 2: Foundational - Docker (11 tasks, ~30 minutes including build)
3. Complete Phase 3: Core Deployment - Helm + Minikube (38 tasks, ~90 minutes)
4. **STOP and VALIDATE**: Application should be fully deployed and functional on Minikube
5. Demo/test the MVP before proceeding to enhancements

**MVP Deliverables**:
- Docker image: ✅ Built and tested
- Kubernetes deployment: ✅ Running on Minikube with 1 replica
- Data persistence: ✅ SQLite database survives pod restarts
- Accessibility: ✅ Application accessible via LoadBalancer IP
- Automation: ✅ Scripts for build, deploy, validate, cleanup

### Incremental Delivery

1. **Foundation Ready** (Phase 1-2): Docker containerization complete
2. **MVP** (+ Phase 3): Full Kubernetes deployment → Test independently → DEMO
3. **Enhanced Configuration** (+ Phase 4): kubectl-ai integration → Test independently → DEMO
4. **Advanced Automation** (+ Phase 5): kagent MCP integration → Test independently → DEMO
5. **Production Ready** (+ Phase 6): Full documentation and testing

### Parallel Team Strategy

With multiple developers:

1. **Team completes Phase 1-2 together** (foundational work)
2. **Once Phase 3 Helm structure ready** (T017-T021 complete):
   - Developer A: Kubernetes templates (T022-T032)
   - Developer B: Minikube scripts (T033-T038)
   - Developer C: Deploy and validate (T039-T054)
3. **Once Phase 3 complete**:
   - Developer A: kubectl-ai integration (Phase 4)
   - Developer B: kagent integration (Phase 5)
   - Developer C: Documentation and polish (Phase 6)

---

## values.yaml Structure Reference

For task T019, the values.yaml should include:

```yaml
# Image configuration
image:
  repository: todo-app
  tag: latest
  pullPolicy: IfNotPresent

# Replica count (fixed for SQLite)
replicaCount: 1

# Service configuration
service:
  type: LoadBalancer
  port: 8000
  targetPort: 8000

# Application configuration
app:
  host: "0.0.0.0"
  port: "8000"
  databasePath: "/app/data/tasks.db"
  logLevel: "INFO"

# OpenAI configuration
openai:
  existingSecret: ""  # Name of existing secret (empty to create new)
  apiKey: ""          # Set via --set flag at install time

# Resource limits
resources:
  requests:
    cpu: 250m
    memory: 512Mi
  limits:
    cpu: 1000m
    memory: 1Gi

# Persistence
persistence:
  enabled: true
  size: 1Gi
  storageClass: ""    # Empty uses default
  accessMode: ReadWriteOnce

# Health checks
livenessProbe:
  initialDelaySeconds: 30
  periodSeconds: 10
  timeoutSeconds: 5
  failureThreshold: 3

readinessProbe:
  initialDelaySeconds: 5
  periodSeconds: 5
  timeoutSeconds: 3
  failureThreshold: 3

# Ingress (optional)
ingress:
  enabled: false
  className: nginx
  hosts:
    - host: todo-app.local
      paths:
        - path: /
          pathType: Prefix
  tls: []

# Security context
securityContext:
  runAsUser: 1000
  runAsNonRoot: true
  fsGroup: 1000
```

---

## Notes

- **[P]** tasks modify different files and can run in parallel
- **[Story]** labels (US1-US5) map tasks to user stories for traceability
- **SQLite Constraint**: Replica count fixed at 1 throughout (T025, T067)
- **Security**: Non-root user (UID 1000) enforced in Dockerfile and Deployment
- **Testing**: Manual validation via scripts and curl commands (no automated tests requested)
- **Minikube**: All deployment scripts target local Minikube cluster
- **Scripts**: Bash scripts for Linux/macOS; may need PowerShell equivalents for Windows
- Commit after each logical task group (e.g., after completing all templates)
- Stop at checkpoints to validate independently before proceeding

---

## Task Count Summary

- **Phase 1 (Setup)**: 5 tasks
- **Phase 2 (Foundational)**: 11 tasks
- **Phase 3 (Core Deployment)**: 38 tasks (US1, US4, US5 combined)
- **Phase 4 (kubectl-ai)**: 9 tasks (US2)
- **Phase 5 (kagent)**: 12 tasks (US3)
- **Phase 6 (Polish)**: 13 tasks
- **TOTAL**: 88 tasks

**Parallel Opportunities**: 25+ tasks marked [P] can run concurrently
**MVP Scope**: Phase 1-3 (54 tasks) delivers fully functional Kubernetes deployment
