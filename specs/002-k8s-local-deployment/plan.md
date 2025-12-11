# Implementation Plan: Local Kubernetes Deployment for AI Todo App

**Branch**: `002-k8s-local-deployment` | **Date**: 2025-12-11 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-k8s-local-deployment/spec.md`

## Summary

Transform the existing AI-powered Todo application into a containerized, Kubernetes-native deployment running on local Minikube cluster. The implementation includes Docker containerization with multi-stage builds, Helm chart templating for consistent deployments, kubectl-ai integration for AI-assisted configuration management, and kagent for MCP-based Kubernetes automation. The deployment ensures data persistence through PersistentVolumes, exposes the application via Ingress/LoadBalancer, and provides a streamlined local development workflow optimized for rapid iteration.

**Key Deliverables**:
- Dockerfile with multi-stage build for FastAPI backend
- Helm chart with templates for all Kubernetes resources (Deployment, Service, ConfigMap, Secret, PVC, Ingress)
- kubectl-ai integration documentation and validation workflows
- kagent MCP server configuration for natural language Kubernetes operations
- Automated deployment scripts for build-load-deploy cycle
- Comprehensive deployment documentation and quickstart guide

## Technical Context

**Language/Version**: Python 3.13+
**Primary Dependencies**:
- Application: FastAPI 0.104+, uvicorn 0.24+, OpenAI Agents SDK 0.1+, OpenAI Chatkit 0.1+, dateparser 1.1.8+, python-dotenv 1.0+
- Infrastructure: Docker 20.10+, Minikube 1.30+, Helm 3.12+, kubectl 1.27+, kubectl-ai (latest), kagent (latest)

**Storage**:
- Application: SQLite (data/tasks.db) for task persistence
- Kubernetes: PersistentVolume with ReadWriteOnce access mode, 1Gi storage, standard StorageClass (Minikube default)

**Testing**:
- Unit: pytest 7.4+, pytest-asyncio 0.21+
- Integration: Minikube deployment validation, service connectivity tests
- End-to-End: Complete user workflows (create task, persist data, pod restarts)
- Validation: kubectl-ai manifest accuracy, kagent command execution success rate

**Target Platform**:
- Container Runtime: Docker Engine running Linux containers
- Orchestration: Kubernetes 1.27+ via Minikube (local cluster)
- Host OS: Linux, macOS, or Windows with WSL2
- Base Image: python:3.13-slim (Debian-based)

**Project Type**: Single web application (monolithic architecture containerized for Kubernetes deployment)

**Performance Goals**:
- Build and deploy to Minikube in under 5 minutes
- Application accessible within 30 seconds of Helm installation
- Code-change-to-redeploy cycle under 2 minutes
- Health checks detect readiness within 10 seconds
- Resource consumption under 2GB RAM and 2 CPU cores

**Constraints**:
- SQLite database limits deployment to single replica (no horizontal scaling without DB migration)
- Minikube resource limits affect number of concurrent pods
- Local storage persistence tied to Minikube cluster lifecycle (data lost on cluster deletion)
- kubectl-ai and kagent require internet connectivity for AI operations
- OpenAI API rate limits may affect high-volume kubectl-ai/kagent usage
- Non-root container execution required (security best practice)

**Scale/Scope**:
- Environment: Local development and testing only (not production-ready)
- Users: Single developer per Minikube instance
- Data Volume: Small-scale task storage (hundreds of tasks, not thousands)
- Deployment Targets: 1 replica (SQLite constraint)
- Namespace: Single dedicated namespace per deployment

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Analysis**: This feature focuses on **infrastructure and deployment** rather than application functionality. All constitutional principles (I-X) govern the AI chatbot application's behavior, architecture, and interaction patterns. This deployment feature **does not modify** any of those principles.

### Principle-by-Principle Review

✅ **I. OpenAI SDK Integration (Chatkit & Agents SDK)**
- **Status**: NO CONFLICT
- **Rationale**: Deployment preserves existing OpenAI SDK usage. Dockerfile includes all required dependencies. Environment variable handling for OPENAI_API_KEY follows constitution constraints (stored in Kubernetes Secret, never hardcoded).

✅ **II. Natural Language Processing**
- **Status**: NO CONFLICT
- **Rationale**: Deployment does not alter NLP capabilities. Application retains all conversational interfaces. Containerization is transparent to natural language processing.

✅ **III. MCP Server Integration**
- **Status**: NO CONFLICT
- **Rationale**: MCP tools (todo_tools.py) remain unchanged. Storage layer (TodoStorage with SQLite) persists via PersistentVolume. MCP protocol compliance maintained.

✅ **IV. Conversational Context Management**
- **Status**: NO CONFLICT
- **Rationale**: Conversation context (ConversationContext) persists in-memory within pods. Stateless deployment pattern aligns with session-based context management.

✅ **V. Structured Action Conversion**
- **Status**: NO CONFLICT
- **Rationale**: Intent recognition and action conversion logic unchanged. Deployment infrastructure transparent to structured action processing.

✅ **VI. Tool Interface Compliance**
- **Status**: NO CONFLICT
- **Rationale**: Agent tools and function interfaces unchanged. Kubernetes environment does not affect tool execution.

✅ **VII. Persistent Task Memory**
- **Status**: NO CONFLICT - ENHANCED
- **Rationale**: PersistentVolume implementation **enhances** persistence by surviving pod restarts. Aligns with constitutional requirement for reliable storage.

✅ **VIII. Clarification Protocol**
- **Status**: NO CONFLICT
- **Rationale**: Deployment does not alter user interaction patterns or clarification workflows.

✅ **IX. Continuous Conversation Flow**
- **Status**: NO CONFLICT
- **Rationale**: Containerized deployment maintains conversation state within session scope. No impact on multi-turn dialogue.

✅ **X. Structured Output Mode**
- **Status**: NO CONFLICT
- **Rationale**: Tool call formats and human-facing responses unchanged by deployment infrastructure.

### **GATE RESULT: ✅ PASSED**

No constitutional violations detected. This feature is **pure infrastructure** and does not require complexity tracking or constitutional amendments. The deployment preserves all application principles while enhancing operational reliability through Kubernetes orchestration.

**Post-Phase-1 Re-check**: Will verify that Dockerfile, Helm templates, and deployment scripts do not inadvertently violate constraints (e.g., ensuring OPENAI_API_KEY remains in environment variables, not hardcoded).

## Project Structure

### Documentation (this feature)

```text
specs/002-k8s-local-deployment/
├── spec.md              # Feature specification (created by /sp.specify)
├── plan.md              # This file (created by /sp.plan)
├── research.md          # Technology and best practices research (Phase 0)
├── data-model.md        # Kubernetes resource data model (Phase 1)
├── quickstart.md        # Deployment quickstart guide (Phase 1)
├── contracts/           # Kubernetes manifest contracts (Phase 1)
│   ├── deployment.yaml       # Deployment resource specification
│   ├── service.yaml          # Service resource specification
│   ├── configmap.yaml        # ConfigMap resource specification
│   ├── secret.yaml           # Secret resource specification (template, no actual secrets)
│   ├── pvc.yaml              # PersistentVolumeClaim specification
│   └── ingress.yaml          # Ingress resource specification
├── checklists/          # Quality validation checklists
│   └── requirements.md       # Requirements checklist (created by /sp.specify)
└── tasks.md             # Implementation tasks (Phase 2, created by /sp.tasks)
```

### Source Code (repository root)

```text
# Existing Application Structure (unchanged)
src/
├── agent/                    # TodoAgent orchestration
│   ├── __init__.py
│   ├── context.py           # Conversation context management
│   └── todo_agent.py        # Main agent with OpenAI Agents SDK
├── chatkit/                 # FastAPI server
│   ├── __init__.py
│   └── server.py            # Web server + ChatKit UI
├── mcp/                     # Model Context Protocol tools
│   ├── __init__.py
│   ├── date_parser.py       # Natural language date parsing
│   ├── schemas.py           # Data schemas
│   └── todo_tools.py        # CRUD operations (add, list, update, delete)
├── models/                  # Data layer
│   ├── __init__.py
│   ├── database.py          # Database initialization
│   └── task_model.py        # Task entity + TodoStorage (SQLite)
├── chatbot_main.py          # Main entry point for AI Chatbot
├── requirements.txt         # Legacy console app dependencies
└── requirements-chatbot.txt # AI Chatbot dependencies

data/                        # SQLite database (gitignored)
└── tasks.db                 # Task storage

tests/                       # Test structure
├── unit/
├── integration/
└── contract/

# NEW: Kubernetes Deployment Infrastructure
deployment/                  # Kubernetes deployment files (NEW)
├── docker/                  # Docker configuration
│   ├── Dockerfile           # Multi-stage build for FastAPI backend
│   ├── .dockerignore        # Exclude unnecessary files from image
│   └── docker-compose.yml   # Optional: local Docker Compose for testing
│
├── helm/                    # Helm chart
│   └── todo-app/            # Helm chart directory
│       ├── Chart.yaml            # Chart metadata
│       ├── values.yaml           # Default configuration values
│       ├── values-dev.yaml       # Development environment overrides
│       ├── .helmignore           # Exclude files from chart package
│       └── templates/            # Kubernetes manifest templates
│           ├── NOTES.txt              # Post-installation notes
│           ├── _helpers.tpl           # Template helper functions
│           ├── deployment.yaml        # Deployment template
│           ├── service.yaml           # Service template
│           ├── configmap.yaml         # ConfigMap template
│           ├── secret.yaml            # Secret template
│           ├── pvc.yaml               # PersistentVolumeClaim template
│           ├── ingress.yaml           # Ingress template (optional)
│           ├── serviceaccount.yaml    # ServiceAccount (optional)
│           └── tests/                 # Helm chart tests
│               └── test-connection.yaml
│
├── kubectl-ai/              # kubectl-ai integration
│   ├── prompts/                  # Sample kubectl-ai prompts
│   │   ├── generate-deployment.txt   # Example: generate Deployment
│   │   ├── validate-helm.txt         # Example: validate Helm templates
│   │   └── optimize-resources.txt    # Example: suggest optimizations
│   └── workflows/                # kubectl-ai workflows
│       └── validate-manifests.sh     # Script to validate YAML with kubectl-ai
│
├── kagent/                  # kagent MCP configuration
│   ├── config.yaml               # kagent configuration
│   ├── kubeconfig-setup.sh       # Script to configure kubeconfig
│   └── commands/                 # Example natural language commands
│       ├── deploy.txt                # Example: "Deploy the todo-app"
│       ├── scale.txt                 # Example: "Scale todo-app to 3 replicas"
│       └── diagnose.txt              # Example: "Why is the pod failing?"
│
└── scripts/                 # Deployment automation scripts
    ├── build-and-load.sh         # Build Docker image and load to Minikube
    ├── deploy.sh                 # End-to-end deployment script
    ├── setup-minikube.sh         # Initialize Minikube with required addons
    ├── validate-deployment.sh    # Validate deployment health
    └── cleanup.sh                # Clean up Minikube resources

# Configuration Files (repository root)
.dockerignore                # Docker build exclusions (NEW)
.env                         # Environment variables (existing, gitignored)
.env.example                 # Environment template (existing)
```

**Structure Decision**:

This deployment feature introduces a new `deployment/` directory at the repository root to house all Kubernetes-related infrastructure. This separation keeps deployment concerns isolated from application code (`src/`) while maintaining a clear organizational structure.

**Rationale**:
- **Isolation**: Application code (`src/`) remains unchanged, reducing risk of breaking existing functionality
- **Discoverability**: All deployment files centralized in `deployment/` directory
- **Scalability**: Future deployment targets (e.g., cloud Kubernetes, Docker Compose) can add subdirectories without cluttering root
- **Helm Standards**: `helm/todo-app/` follows standard Helm chart structure for compatibility with Helm tooling
- **Tooling Integration**: Separate directories for kubectl-ai and kagent configurations enable clear workflows

**Directory Purposes**:
- `deployment/docker/`: Dockerfile and container build configuration
- `deployment/helm/todo-app/`: Complete Helm chart with templates and values
- `deployment/kubectl-ai/`: AI-assisted configuration generation and validation
- `deployment/kagent/`: MCP-based Kubernetes automation configuration
- `deployment/scripts/`: Automation scripts for build, deploy, validate, cleanup workflows

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**Status**: N/A - No constitutional violations detected.

This feature operates entirely at the infrastructure layer and does not require complexity tracking.

## Phase 0: Research & Technology Selection

**Status**: ✅ IN PROGRESS (research agent running)

The research phase documents technology decisions, best practices, and architectural patterns for:

1. **Docker Containerization**:
   - Multi-stage build patterns for Python FastAPI applications
   - Security best practices (non-root users, minimal base images)
   - Layer optimization and caching strategies
   - Health check implementation for Kubernetes probes

2. **Helm Chart Architecture**:
   - Standard Helm chart directory layout and organization
   - values.yaml structure and parameterization strategies
   - Template best practices (conditionals, loops, helper functions)
   - Chart versioning, dependencies, and lifecycle management

3. **Kubernetes Manifest Patterns**:
   - Deployment strategies (rolling updates, readiness/liveness probes)
   - Resource requests and limits sizing for Python applications
   - ConfigMap and Secret management best practices
   - PersistentVolume patterns for local development with Minikube

4. **kubectl-ai Integration**:
   - Common use cases for AI-assisted YAML generation
   - Validation and linting workflows with kubectl-ai
   - Prompt engineering patterns for generating Kubernetes manifests
   - Integration into CI/CD and local development workflows

5. **kagent MCP Configuration**:
   - MCP server architecture for Kubernetes operations
   - Natural language command patterns and intent recognition
   - Kubeconfig authentication and cluster connection setup
   - Error diagnostics and troubleshooting workflows

**Output**: `research.md` with consolidated findings, decisions, rationales, and alternatives for each technology area.

## Phase 1: Design & Contracts

**Prerequisites**: `research.md` complete

### 1.1 Data Model (Kubernetes Resources)

**Output**: `data-model.md`

Document the Kubernetes resource data model covering:

**Core Resources**:
- **Deployment**: Pod template, replica count, image reference, environment variables, volume mounts, resource limits, health checks
- **Service**: Selector labels, port mappings, service type (ClusterIP/LoadBalancer)
- **ConfigMap**: Non-sensitive configuration (CHATBOT_HOST, CHATBOT_PORT, DATABASE_PATH, LOG_LEVEL)
- **Secret**: Sensitive data (OPENAI_API_KEY, base64 encoded)
- **PersistentVolumeClaim**: Storage request (size, access mode, storage class)
- **Ingress**: Hostname rules, path mappings, TLS configuration (optional)

**Resource Relationships**:
- Deployment → references ConfigMap, Secret, PVC
- Deployment → creates Pods with specific labels
- Service → selects Pods via label selectors
- Ingress → routes traffic to Service
- PVC → provides storage to Deployment pods

**Helm Parameterization**:
- Which values are configurable via values.yaml
- Default values and override patterns
- Conditional resource creation (e.g., Ingress enabled/disabled)

### 1.2 API Contracts (Kubernetes Manifests)

**Output**: `contracts/` directory with YAML specifications

Generate Kubernetes manifest contracts (not Helm templates, but concrete YAML examples):

1. **deployment.yaml**: Example Deployment manifest with:
   - Container specification (image, ports, env vars)
   - Resource requests/limits
   - Liveness/readiness probes
   - Volume mounts
   - Security context (non-root user)

2. **service.yaml**: Example Service manifest with:
   - Port configuration
   - Selector labels
   - Service type

3. **configmap.yaml**: Example ConfigMap with application configuration

4. **secret.yaml**: Template Secret manifest (placeholder values, not actual secrets)

5. **pvc.yaml**: Example PersistentVolumeClaim manifest

6. **ingress.yaml**: Example Ingress manifest (optional, for hostname-based access)

These contracts serve as:
- Reference implementations for Helm templates
- Validation targets for kubectl-ai
- Documentation for manual deployments

### 1.3 Quickstart Guide

**Output**: `quickstart.md`

Create a step-by-step quickstart guide covering:

1. **Prerequisites**:
   - Required tools and versions
   - Minikube installation and setup
   - OpenAI API key acquisition

2. **Quick Deploy (< 5 minutes)**:
   ```bash
   # Start Minikube
   ./deployment/scripts/setup-minikube.sh

   # Build and deploy
   ./deployment/scripts/deploy.sh

   # Access application
   minikube service todo-app --url
   ```

3. **Verify Deployment**:
   - Health check commands
   - Testing the application
   - Viewing logs and pod status

4. **Common Operations**:
   - Scaling replicas (note: limited to 1 for SQLite)
   - Updating configuration
   - Rolling back deployments
   - Cleaning up resources

5. **Troubleshooting**:
   - Common error scenarios
   - Diagnostic commands
   - Resolution steps

### 1.4 Agent Context Update

**Action**: Run agent context update script

```bash
.specify/scripts/powershell/update-agent-context.ps1 -AgentType claude
```

This updates the Claude-specific context file with new technologies from this plan:
- Docker containerization patterns
- Kubernetes resource management
- Helm chart templating
- kubectl-ai integration
- kagent MCP configuration

Preserves manual additions between markers while adding deployment-specific context.

## Phase 2: Implementation Architecture

**Prerequisites**: Phase 1 complete (data-model.md, contracts/, quickstart.md)

Phase 2 architecture will be detailed after Phase 0 research completes and Phase 1 design is finalized. At a high level, Phase 2 will cover:

### Implementation Phases

**Phase 2.1: Docker Containerization**
- Create Dockerfile with multi-stage build
- Implement .dockerignore for build optimization
- Configure health check endpoint
- Test local container execution

**Phase 2.2: Helm Chart Development**
- Initialize Helm chart structure
- Create templates for all Kubernetes resources
- Implement values.yaml with sensible defaults
- Add helper functions and conditionals
- Write Helm chart tests

**Phase 2.3: Minikube Deployment**
- Develop setup-minikube.sh script
- Implement build-and-load.sh for image management
- Create deploy.sh for end-to-end deployment
- Develop validate-deployment.sh for health checks

**Phase 2.4: kubectl-ai Integration**
- Create sample prompts for common operations
- Develop validation workflows
- Document kubectl-ai usage patterns
- Integrate into deployment scripts

**Phase 2.5: kagent MCP Configuration**
- Configure kagent for Kubernetes cluster access
- Define natural language command patterns
- Implement MCP server for Kubernetes operations
- Create example commands and workflows

**Phase 2.6: Testing & Documentation**
- Unit tests for Dockerfile
- Integration tests for Kubernetes deployment
- End-to-end user workflow tests
- Complete deployment documentation
- Record demo video or screenshots

## Next Steps

1. **Wait for Research Completion**: Phase 0 research agent is currently running to gather best practices
2. **Generate research.md**: Consolidate research findings into structured document
3. **Create Data Model**: Document Kubernetes resource relationships and Helm parameterization
4. **Generate Contracts**: Create example Kubernetes manifests for all resources
5. **Write Quickstart Guide**: Provide step-by-step deployment instructions
6. **Run `/sp.tasks`**: Generate detailed implementation tasks after planning is complete

## Notes

- **SQLite Limitation**: Single-replica deployment constraint documented in spec. Migration to PostgreSQL/MySQL required for horizontal scaling (out of scope for this feature).
- **Local Only**: This deployment targets local development with Minikube. Cloud deployment (EKS, GKE, AKS) is explicitly out of scope.
- **Security**: Non-root container execution, Secret management, and network policies will be implemented per security best practices.
- **Automation**: kubectl-ai and kagent integrations enhance developer experience but are optional components.
- **Resource Sizing**: Initial resource requests (250m CPU, 512Mi RAM) and limits (1000m CPU, 1Gi RAM) based on FastAPI application profiling. May require tuning based on actual usage.

---

**Plan Status**: ⏳ Phase 0 research in progress. Phase 1 design will begin upon research completion.
