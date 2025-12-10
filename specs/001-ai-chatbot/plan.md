# Implementation Plan: Integrated AI Chatbot for Todo Management

**Branch**: `001-ai-chatbot` | **Date**: 2025-12-10 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-ai-chatbot/spec.md`

## ✅ Constitution Amended - Approved for Implementation

Constitution has been updated (2025-12-10) to support AI features via Amendments V-VII. Original console app principles remain intact.

## Summary

Build an intelligent conversational interface that allows users to manage their todo lists through natural language commands (e.g., "Reschedule my morning meetings to 2 PM"). The system integrates OpenAI ChatKit for UI, OpenAI Agents SDK for intent processing, and MCP for tool protocol, interpreting user intent to perform CRUD operations without requiring menu navigation or command syntax.

**Technical Approach** (from research.md):
- OpenAI ChatKit: Conversational UI with FastAPI backend
- OpenAI Agents SDK: Agent orchestration with function tools
- MCP (Model Context Protocol): Standardized tool interface
- SQLite: Task persistence (replacing in-memory storage)

## Technical Context

**Language/Version**: Python 3.13+ (matches existing project)
**Primary Dependencies**:
  - openai-chatkit (UI layer, requires FastAPI)
  - openai-agents (agent framework)
  - openai-mcp-sdk (tool protocol)
  - openai (API client)
  - FastAPI (web server for ChatKit)
  - uvicorn (ASGI server)
  - python-dateutil (date/time parsing)
  - sqlite3 (built-in, for persistence)

**Storage**: SQLite database (tasks.db) - **VIOLATES in-memory principle**
**Testing**: pytest with fixtures for agent/tool testing
**Target Platform**: Local development server (localhost:8000)
**Project Type**: Hybrid - Console CLI + Web API for chatbot interface
**Performance Goals**:
  - <3s response time for 95% of chat interactions
  - <10s from user input to task operation confirmation
  - 85% intent classification accuracy

**Constraints**:
  - OpenAI API rate limits and costs
  - Requires internet connectivity
  - API key management (environment variables)
  - English language only (initial release)

**Scale/Scope**:
  - Single-user system
  - ~5-10 MCP tools (CRUD + query operations)
  - ~500 lines of new agent/integration code

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### ❌ GATE FAILURES

This feature violates **3 out of 4** core constitutional principles:

| Principle | Status | Violation Details |
|-----------|--------|-------------------|
| **I. In-Memory Storage** | ❌ **VIOLATED** | Feature requires SQLite database for persistence across chat sessions (FR-017). Cannot maintain conversation context and task history with in-memory storage. |
| **II. Console Interface Only** | ❌ **VIOLATED** | Feature requires FastAPI web server for OpenAI ChatKit integration. ChatKit is web-based, uses HTTP POST endpoint, cannot work with pure console print/input. |
| **III. Python Standard Library** | ❌ **VIOLATED** | Feature requires 6 external dependencies: openai-chatkit, openai-agents, openai-mcp-sdk, openai, fastapi, uvicorn. These are NOT optional - they are the core requirement per spec. |
| **IV. Clean Architecture** | ✅ **PASSED** | Feature maintains separation: TodoManager (existing), MCPTools (integration), Agent (orchestration), ChatKit (presentation). |

### ✅ Decision: Constitution Amended

**RESOLVED**: Constitution updated with Amendments V-VII to allow:
- External dependencies for AI/ML features (Amendment VI)
- Hybrid interface supporting both Console and Web API (Amendment V)
- Persistent storage for conversational features (Amendment VII)

Original console app (`python main.py`) remains unchanged and dependency-free.
New AI chatbot (`python chatbot_main.py`) uses advanced features.

## Project Structure

### Documentation (this feature)

```text
specs/001-ai-chatbot/
├── plan.md              # This file (/sp.plan command output)
├── spec.md              # Feature requirements (complete)
├── research.md          # Technology research (complete)
├── data-model.md        # Data models and schemas (complete)
├── checklists/
│   └── requirements.md  # Requirements checklist (complete)
├── contracts/
│   └── mcp-tools.json   # MCP tool definitions (exists)
└── tasks.md             # Implementation tasks (NOT YET CREATED - awaiting user approval)
```

### Source Code (repository root)

```text
src/
├── todo_app.py          # [EXISTING] TodoApp class (in-memory CRUD)
├── main.py              # [EXISTING] Console entry point
├── test_todo_app.py     # [EXISTING] Unit tests
├── requirements.txt     # [UPDATE] Add new dependencies
│
├── models/              # [NEW] Data layer
│   ├── __init__.py
│   ├── task_model.py    # SQLite Task model
│   └── database.py      # DB connection and schema
│
├── mcp/                 # [NEW] MCP tool layer
│   ├── __init__.py
│   ├── todo_tools.py    # MCP-compliant CRUD tools
│   └── schemas.py       # Tool input/output schemas
│
├── agent/               # [NEW] Agent orchestration
│   ├── __init__.py
│   ├── todo_agent.py    # OpenAI Agents SDK integration
│   └── context.py       # Session and conversation context
│
├── chatkit/             # [NEW] Web interface
│   ├── __init__.py
│   ├── server.py        # FastAPI app + ChatKit endpoint
│   └── static/          # ChatKit UI assets (if needed)
│
└── chatbot_main.py      # [NEW] Entry point for chatbot mode

tests/
├── test_todo_app.py     # [EXISTING] Original tests
├── unit/                # [NEW] Unit tests
│   ├── test_models.py
│   ├── test_mcp_tools.py
│   └── test_agent.py
├── integration/         # [NEW] Integration tests
│   ├── test_agent_tools.py
│   └── test_chatkit_endpoint.py
└── contract/            # [NEW] MCP contract tests
    └── test_mcp_compliance.py
```

**Structure Decision**: Hybrid single-project structure. Existing console app remains functional in `src/todo_app.py` + `main.py`. New chatbot functionality added as separate modules with new entry point `chatbot_main.py`. This allows:
- Backward compatibility: `python main.py` runs original console app
- New capability: `python chatbot_main.py` runs AI chatbot server
- Shared logic: Both can use same TodoManager after migration to SQLite

## Complexity Tracking

> **Constitution violations require justification**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| **External Dependencies** (6 packages) | OpenAI ChatKit, Agents SDK, and MCP are **explicit requirements** in feature spec. Natural language understanding requires trained models (OpenAI GPT). No viable standard-library alternative exists for conversational AI. | Standard library `input()` with regex/pattern matching cannot understand natural language ("reschedule tomorrow" vs "move to 2pm"). User explicitly requested OpenAI integration. |
| **Web Framework** (FastAPI + uvicorn) | OpenAI ChatKit is web-based technology. It requires HTTP POST endpoint for chat messages. Cannot integrate with console print/input. | Custom WebSocket with console could theoretically work, but ChatKit SDK only supports HTTP. Building custom chat UI would take 10x longer and defeat purpose of using ChatKit. |
| **Persistent Storage** (SQLite) | FR-017: "System MUST persist todo data across chat sessions." Conversational context requires referencing past interactions ("reschedule that meeting"). In-memory storage loses context on restart. | In-memory storage physically cannot satisfy the requirement. Each chat session would start fresh, breaking conversation flow. Users would lose all tasks between sessions. |
| **Project Scope Increase** | Adding 4 new directories (models/, mcp/, agent/, chatkit/) increases project complexity significantly. | Cannot implement agent-based architecture without separation of concerns. Cramming all logic into single file would violate Principle IV (Clean Architecture). Feature complexity demands modular structure. |

## Phase 0: Research (COMPLETED)

✅ All research completed in `research.md`:
- OpenAI ChatKit: Official product, FastAPI integration, streaming support
- OpenAI Agents SDK: Function tools, guardrails, observability
- MCP SDK: Standardized tool protocol, JSON schemas
- Date/time parsing: python-dateutil for natural language dates
- Storage: SQLite for persistence, alembic for migrations (if needed)

**Key Decisions**:
- ChatKit over Gradio (official OpenAI product)
- Agents SDK over Swarm (production-ready successor)
- SQLite over PostgreSQL (simpler, no server)
- MCP for tool protocol (standardization, future-proof)

## Phase 1: Design (COMPLETED)

✅ **data-model.md**:
- Task entity with SQLite schema
- ConversationSession for context management
- MCPToolCall for observability
- State transitions and validation rules

✅ **contracts/mcp-tools.json**:
- MCP-compliant tool definitions exist

✅ **quickstart.md**: Generated below

## Phase 2: Tasks (READY)

✅ **Constitution check passed** - Ready to proceed with implementation.

**Next Steps**:
1. ✅ Constitution amended (completed 2025-12-10)
2. ✅ quickstart.md created (see below)
3. ⏭️ Run `/sp.tasks` to generate implementation task list
4. ⏭️ Document ADRs for architectural decisions

## Architectural Decisions Requiring ADR

After user approval, the following decisions should be documented:

1. **"Hybrid Architecture: Console + Web API"** - Decision to maintain both interfaces
2. **"SQLite for Task Persistence"** - Migration from in-memory to database storage
3. **"OpenAI Agents SDK Integration"** - Agent framework selection and tool protocol

Run `/sp.adr <title>` for each after user confirms approach.

---

**Status**: ✅ **APPROVED - Ready for Task Generation** (Run `/sp.tasks` to continue)
