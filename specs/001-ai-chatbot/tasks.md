# Implementation Tasks: AI Chatbot Todo Manager

**Feature**: Integrated AI Chatbot for Todo Management
**Branch**: `001-ai-chatbot`
**Status**: Ready for Implementation
**Total Tasks**: 52
**Estimated MVP**: Phase 1-4 (US1 + US2)

---

## Task Organization

Tasks are organized by **user story** to enable independent implementation and testing. Each phase represents a complete, testable increment of functionality.

### Task Format

```
- [ ] [T###] [P] [US#] Description with file path
```

- **T###**: Task ID in execution order
- **[P]**: Parallelizable (can run independently)
- **[US#]**: User Story label (US1, US2, etc.)
- **File path**: Exact file to create/modify

---

## Implementation Strategy

### MVP Scope (Phases 1-4)
Start with **User Story 1 (Task Creation)** and **User Story 2 (Task Queries)** to deliver core value quickly. This provides a functional chatbot that can add and list tasks via natural language.

### Incremental Delivery
Each user story phase is independently testable:
- US1 complete → Users can create tasks
- US2 complete → Users can query tasks
- US3 complete → Users can update tasks
- US4 complete → Users can delete tasks
- US5 complete → Full conversational AI

### Parallel Execution
Tasks marked **[P]** can be implemented in parallel by different developers or sessions.

---

## Phase 1: Setup & Project Initialization

**Goal**: Prepare project structure and dependencies for AI chatbot development.

### Tasks

- [x] T001 Create requirements-chatbot.txt in src/ with dependencies: openai-chatkit, openai-agents, openai-mcp-sdk, openai, fastapi, uvicorn[standard], python-dateutil, pytest, pytest-asyncio
- [x] T002 [P] Create .env.example file in project root with OPENAI_API_KEY, CHATBOT_HOST, CHATBOT_PORT, DATABASE_PATH, LOG_LEVEL placeholders
- [x] T003 [P] Add .env to .gitignore if not already present
- [x] T004 [P] Create src/models/__init__.py as empty module initialization file
- [x] T005 [P] Create src/mcp/__init__.py as empty module initialization file
- [x] T006 [P] Create src/agent/__init__.py as empty module initialization file
- [x] T007 [P] Create src/chatkit/__init__.py as empty module initialization file
- [x] T008 [P] Create tests/unit/__init__.py as empty test package file
- [x] T009 [P] Create tests/integration/__init__.py as empty test package file
- [x] T010 [P] Create tests/contract/__init__.py as empty test package file

**Acceptance**: All directories and dependency files created. `pip install -r src/requirements-chatbot.txt` succeeds.

---

## Phase 2: Foundational Layer (Blocking Prerequisites)

**Goal**: Build database storage, MCP tool infrastructure, and basic agent framework that ALL user stories depend on.

**Dependencies**: Phase 1 complete.

### Database Layer

- [x] T011 Create src/models/database.py with SQLite schema from data-model.md including tasks table, indexes, and update trigger
- [x] T012 Create src/models/task_model.py with Task dataclass and TodoStorage class implementing add_task, get_task, list_tasks, update_task, delete_task methods
- [x] T013 Add database initialization script in src/models/database.py with create_tables() function and CLI entry point for manual init

### MCP Tool Layer

- [x] T014 Create src/mcp/schemas.py with Pydantic models for AddTaskInput, UpdateTaskInput, DeleteTaskInput, ListTasksInput, TaskOutput
- [x] T015 Create src/mcp/todo_tools.py implementing @function_tool decorated add_task function using TodoStorage
- [x] T016 Implement @function_tool decorated list_tasks function in src/mcp/todo_tools.py with filter support (status, priority, search_text, date range)
- [x] T017 Implement @function_tool decorated update_task function in src/mcp/todo_tools.py with partial updates
- [x] T018 Implement @function_tool decorated delete_task function in src/mcp/todo_tools.py with confirmation logic for completed tasks

### Date/Time Parsing

- [x] T019 Create src/mcp/date_parser.py with parse_natural_datetime function using dateparser to convert natural language to ISO 8601 date/time tuples

### Agent Foundation

- [x] T020 Create src/agent/context.py with ConversationContext class managing session_id, referenced_tasks, last_action
- [x] T021 Create src/agent/todo_agent.py with TodoAgent class using OpenAI Agents SDK, registering all MCP tools from src/mcp/todo_tools.py
- [x] T022 Add agent instructions to src/agent/todo_agent.py: "You are a helpful todo list assistant. Parse user intent and use tools to manage tasks via natural language."

**Acceptance**: Database initializes successfully. All 4 MCP tools are callable. Agent loads without errors.

**Test Command**: `python -m src.models.database && python -m src.mcp.todo_tools && python -m src.agent.todo_agent`

---

## Phase 3: User Story 1 - Natural Language Task Creation (P1)

**Goal**: Users can create new tasks by describing what they need to do in natural conversation.

**Dependencies**: Phase 2 (Foundational) complete.

**Independent Test**: Say "Remind me to call John tomorrow at 3 PM" → Task created with title "Call John", due_date "2025-12-11", due_time "15:00:00"

### Tasks

- [x] T023 [US1] Enhance add_task tool in src/mcp/todo_tools.py to parse datetime parameter using parse_natural_datetime before storage
- [x] T024 [US1] Add natural language datetime examples to agent instructions in src/agent/todo_agent.py: "tomorrow", "next Monday", "at 5pm"
- [x] T025 [US1] Implement task creation confirmation message formatting in add_task tool returning friendly message like "Task 'X' created for tomorrow at 3 PM"
- [x] T026 [US1] Add error handling in add_task tool for invalid dates (e.g., "February 30") returning user-friendly error message

### Integration

- [x] T027 [US1] Create src/chatkit/server.py with FastAPI app, CORS middleware, and /health endpoint
- [x] T028 [US1] Add POST /chatkit endpoint in src/chatkit/server.py integrating OpenAI ChatKit with TodoAgent
- [x] T029 [US1] Implement streaming response handler in src/chatkit/server.py for real-time chat updates
- [x] T030 [US1] Create src/chatbot_main.py entry point with uvicorn server startup, environment variable loading, and graceful shutdown

**Acceptance Criteria**:
1. ✅ User says "Add a task to buy groceries" → Task created with title "Buy groceries", status "incomplete"
2. ✅ User says "Remind me to call mom at 5 PM tomorrow" → Task created with correct date/time
3. ✅ User says "Create a task to prepare presentation for Monday's meeting with notes about sales figures" → Task with title and description created

**Test Command**: `python src/chatbot_main.py` then open http://localhost:8000 and try creation commands

---

## Phase 4: User Story 2 - Natural Language Task Queries (P1)

**Goal**: Users can ask about their tasks in natural language and receive formatted responses.

**Dependencies**: Phase 2 (Foundational) complete. Can run in parallel with US1 implementation.

**Independent Test**: Create several tasks, ask "What do I need to do today?" → Bot lists all tasks due today

### Tasks

- [x] T031 [P] [US2] Enhance list_tasks tool in src/mcp/todo_tools.py to support "today", "tomorrow" date filter keywords by computing date range
- [x] T032 [P] [US2] Add search_text functionality to list_tasks tool for queries like "Do I have any meetings?"
- [x] T033 [P] [US2] Implement task list formatting helper function in src/mcp/todo_tools.py returning markdown-formatted task list with status symbols ([x] / [ ])
- [x] T034 [P] [US2] Add agent instructions to src/agent/todo_agent.py for interpreting query intent: "What's on my list?", "What do I have tomorrow?", "Show finished tasks"
- [x] T035 [P] [US2] Implement empty list handling in list_tasks returning friendly message "You have no tasks!" instead of empty array

**Acceptance Criteria**:
1. ✅ User asks "What's on my todo list?" → System displays all tasks with status, title, due dates
2. ✅ User asks "What do I have tomorrow?" → System lists only tasks scheduled for next day
3. ✅ User asks "What have I finished?" → System shows only completed tasks
4. ✅ User asks "Do I have any meetings today?" → System returns tasks containing "meeting" scheduled for today

**Test Command**: Create test tasks via add_task, then query using chatbot

---

## Phase 5: User Story 3 - Natural Language Task Updates (P2)

**Goal**: Users can modify existing tasks through conversational commands.

**Dependencies**: Phase 2 (Foundational) + Phase 3 (US1) + Phase 4 (US2) complete.

**Independent Test**: Create task "Meeting at 10 AM", say "Reschedule my meeting to 2 PM" → Task time updated to 14:00:00

### Tasks

- [ ] T036 [US3] Add task search logic to update_task tool in src/mcp/todo_tools.py: when user says "my meeting", search by title keyword and return matching task IDs
- [ ] T037 [US3] Implement ambiguity handling in src/agent/todo_agent.py: when multiple tasks match, ask user "Which task? 1) Task A, 2) Task B"
- [ ] T038 [US3] Add agent instructions for update patterns: "reschedule X to Y", "change X to Y", "mark X as done", "add note to X"
- [ ] T039 [US3] Enhance update_task tool to support partial updates (only provided fields change, others remain)
- [ ] T040 [US3] Implement "mark as done" shorthand in agent instructions mapping to update_task with status="complete"

**Acceptance Criteria**:
1. ✅ User has task "Team meeting at 10 AM", says "Reschedule my morning meetings to 2 PM" → Task time updated
2. ✅ User has task "Call John", says "Change that to call Sarah instead" → Most recent task title updated
3. ✅ User has multiple tasks, says "Mark my presentation task as done" → Matching task marked complete
4. ✅ User says "Add a note to my grocery task: don't forget milk" → Description appended/updated

**Test Command**: Create tasks, attempt various update commands through chatbot

---

## Phase 6: User Story 4 - Natural Language Task Deletion (P2)

**Goal**: Users can remove tasks using natural language without remembering task IDs.

**Dependencies**: Phase 2 (Foundational) + Phase 3 (US1) + Phase 4 (US2) complete. Can run in parallel with US3.

**Independent Test**: Create task "Old task", say "Delete the old task" → Task removed from list

### Tasks

- [ ] T041 [P] [US4] Add task search by keyword to delete_task tool in src/mcp/todo_tools.py similar to update_task
- [ ] T042 [P] [US4] Implement confirmation prompt in src/agent/todo_agent.py for completed task deletion: "This task is complete. Delete anyway?"
- [ ] T043 [P] [US4] Add bulk deletion support: "clear all finished tasks" → delete_task called for each completed task with confirmation
- [ ] T044 [P] [US4] Add agent instructions for deletion patterns: "delete X", "remove X", "clear all finished", "never mind about that last task"
- [ ] T045 [P] [US4] Implement "last task" reference in src/agent/context.py tracking most recently created task_id for deletion

**Acceptance Criteria**:
1. ✅ User has task "Buy groceries", says "Delete the grocery task" → Task removed
2. ✅ User has multiple completed tasks, says "Clear all my finished tasks" → All complete tasks removed
3. ✅ User just added task, says "Never mind about that last task" → Most recent task deleted

**Test Command**: Create test tasks (some complete), attempt deletion commands

---

## Phase 7: User Story 5 - Context-Aware Conversation (P3)

**Goal**: Chatbot maintains conversation context and handles follow-up commands.

**Dependencies**: All previous phases (US1-US4) complete.

**Independent Test**: Say "Add a task to call John" then "Make that tomorrow at 10 AM" → Bot updates just-created task

### Tasks

- [ ] T046 [US5] Enhance ConversationContext in src/agent/context.py to track last_created_task_id, last_listed_tasks (array), last_action_type
- [ ] T047 [US5] Implement context update hooks in all MCP tools: after add_task, store task_id in context; after list_tasks, store task IDs
- [ ] T048 [US5] Add pronoun resolution to agent instructions: "that task", "the second one", "this task" → resolve to context.referenced_tasks
- [ ] T049 [US5] Implement ordinal reference handling: "Mark the second one as done" → map to context.last_listed_tasks[1]
- [ ] T050 [US5] Add follow-up command patterns to agent instructions: "Actually, make that...", "Also add a note...", "Change the time..."

**Acceptance Criteria**:
1. ✅ User creates task, says "Actually, make that due tomorrow" → Most recent task updated
2. ✅ User asks "What's on my list?" (bot shows 3 tasks), says "Mark the second one as done" → Second task from previous response marked complete
3. ✅ User discussing task, says "Also add a note about budget constraints" → Note added to current task in context

**Test Command**: Test multi-turn conversations with context references

---

## Phase 8: Polish & Cross-Cutting Concerns

**Goal**: Production-ready deployment with error handling, documentation, and observability.

**Dependencies**: All user story phases (US1-US5) complete.

### Error Handling

- [ ] T051 Add global exception handler in src/chatkit/server.py catching OpenAI API errors (rate limits, auth failures) and returning user-friendly messages
- [ ] T052 Implement graceful degradation in src/agent/todo_agent.py: if OpenAI unavailable, return "I'm having trouble connecting. Try again later."
- [ ] T053 Add input validation to all MCP tools in src/mcp/todo_tools.py: title max length, priority enum, date format validation
- [ ] T054 Add logging configuration in src/chatbot_main.py using Python logging module with INFO level for production, DEBUG for development

### Testing (Optional - only if explicitly requested)

- [ ] T055 Create tests/unit/test_models.py with pytest fixtures testing TodoStorage CRUD operations
- [ ] T056 Create tests/unit/test_mcp_tools.py testing each MCP tool function with mock TodoStorage
- [ ] T057 Create tests/unit/test_date_parser.py testing parse_natural_datetime with various natural language inputs
- [ ] T058 Create tests/integration/test_agent_tools.py testing full agent → tool → database flow
- [ ] T059 Create tests/integration/test_chatkit_endpoint.py testing FastAPI endpoint with mock agent
- [ ] T060 Create tests/contract/test_mcp_compliance.py validating tool schemas match contracts/mcp-tools.json

### Documentation

- [ ] T061 Update README.md at project root adding "AI Chatbot Mode" section with quickstart instructions
- [ ] T062 Create API documentation in src/chatkit/server.py using FastAPI @app.get("/docs") for OpenAPI schema
- [ ] T063 Add inline code comments to complex functions in src/mcp/date_parser.py and src/agent/context.py

### Deployment

- [ ] T064 Create deployment script .specify/scripts/deploy-chatbot.sh (or .ps1 for Windows) with venv setup, dependency install, DB init, server start
- [ ] T065 Add environment variable validation in src/chatbot_main.py checking OPENAI_API_KEY is set before starting server
- [ ] T066 Create systemd service file (Linux) or equivalent (Windows) for running chatbot as background service

**Acceptance**: All error cases handled gracefully. Documentation complete. Server starts and runs reliably.

---

## Dependencies Between User Stories

```mermaid
graph TD
    Setup[Phase 1: Setup] --> Foundation[Phase 2: Foundation]
    Foundation --> US1[Phase 3: US1 - Task Creation]
    Foundation --> US2[Phase 4: US2 - Task Queries]
    Foundation --> US3[Phase 5: US3 - Task Updates]
    Foundation --> US4[Phase 6: US4 - Task Deletion]

    US1 --> US3
    US2 --> US3
    US1 --> US4
    US2 --> US4

    US1 --> US5[Phase 7: US5 - Context]
    US2 --> US5
    US3 --> US5
    US4 --> US5

    US5 --> Polish[Phase 8: Polish]
```

**Key Insights**:
- **US2 (Queries) is independent** of US1 (Creation) after Foundation
- **US3 and US4 require US1+US2** (need to create and query tasks first)
- **US5 depends on all previous stories** (needs full context to be useful)

---

## Parallel Execution Opportunities

### Parallel Group 1 (After Phase 1)
All Phase 2 tasks marked [P] can run in parallel:
- Database layer (T011-T013)
- MCP schemas (T014)
- Date parser (T019)
- Agent context (T020)

### Parallel Group 2 (After Phase 2)
- **US1 (Creation)** and **US2 (Queries)** can be implemented by different developers simultaneously
- Both only depend on Phase 2 (Foundation)

### Parallel Group 3 (After US1+US2)
- **US3 (Updates)** and **US4 (Deletion)** can run in parallel
- Both require US1+US2 but are independent of each other

### Parallel Group 4 (Phase 8)
- All testing tasks (T055-T060) can run in parallel
- Documentation tasks (T061-T063) can run in parallel

---

## Task Summary

| Phase | User Story | Priority | Tasks | Parallelizable | MVP? |
|-------|------------|----------|-------|----------------|------|
| 1 | Setup | - | T001-T010 (10) | 8/10 | ✅ |
| 2 | Foundation | - | T011-T022 (12) | 0/12 | ✅ |
| 3 | US1 - Creation | P1 | T023-T030 (8) | 0/8 | ✅ |
| 4 | US2 - Queries | P1 | T031-T035 (5) | 5/5 | ✅ |
| 5 | US3 - Updates | P2 | T036-T040 (5) | 0/5 | - |
| 6 | US4 - Deletion | P2 | T041-T045 (5) | 5/5 | - |
| 7 | US5 - Context | P3 | T046-T050 (5) | 0/5 | - |
| 8 | Polish | - | T051-T066 (16) | 10/16 | - |
| **TOTAL** | | | **66** | **28** | **35** |

**MVP Scope**: Tasks T001-T035 (Phases 1-4) = 35 tasks
**Parallelizable**: 28 tasks can run independently
**Sequential**: 38 tasks must run in order

---

## Getting Started

### For MVP Implementation (Phases 1-4)

1. **Phase 1** (Setup): Run tasks T001-T010 in any order. Install dependencies.
2. **Phase 2** (Foundation): Build database (T011-T013), MCP tools (T014-T018), date parser (T019), agent (T020-T022) sequentially.
3. **Phase 3** (US1): Implement task creation (T023-T030) including FastAPI server and chatbot entry point.
4. **Phase 4** (US2): Add query functionality (T031-T035) in parallel or after US1.

**Test MVP**: `python src/chatbot_main.py` → Create and query tasks via natural language

### For Full Feature (Phases 5-8)

5. **Phase 5** (US3): Add task updates (T036-T040)
6. **Phase 6** (US4): Add task deletion (T041-T045) in parallel with US3
7. **Phase 7** (US5): Add context awareness (T046-T050)
8. **Phase 8** (Polish): Error handling, tests, docs, deployment (T051-T066)

---

## Validation Checklist

Before marking phase complete, verify:

- [ ] All tasks in phase completed (checkboxes checked)
- [ ] Acceptance criteria tested and passing
- [ ] No unhandled errors or warnings
- [ ] Code follows clean architecture (per constitution)
- [ ] File paths match plan.md structure
- [ ] Natural language commands work as specified in spec.md

---

**Next Step**: Run `/sp.implement` or start with Phase 1 Setup tasks manually.
