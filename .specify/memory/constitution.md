<!--
=============================================================================
SYNC IMPACT REPORT - Constitution Update
=============================================================================
Version Change: 1.0.0 → 2.0.0 (MAJOR)
Date: 2025-12-10
Change Type: Complete architectural redesign

MODIFIED PRINCIPLES:
- Principle I: "In-Memory Storage" → "OpenAI SDK Integration"
- Principle II: "Console Interface Only" → "Natural Language Processing"
- Principle III: "Python Standard Library" → "MCP Server Integration"
- Principle IV: "Clean Architecture" → "Conversational Context Management"

REMOVED SECTIONS:
- Advanced Features Amendments (V-VII)
- Application Modes (Simple Mode / AI Mode)

ADDED PRINCIPLES:
- Principle V: "Structured Action Conversion"
- Principle VI: "Tool Interface Compliance"
- Principle VII: "Persistent Task Memory"
- Principle VIII: "Clarification Protocol"
- Principle IX: "Continuous Conversation Flow"
- Principle X: "Structured Output Mode"

TEMPLATES REQUIRING UPDATES:
- ✅ plan-template.md: Constitution Check section must reference new AI/chatbot principles
- ✅ spec-template.md: Requirements sections should align with conversational interface expectations
- ✅ tasks-template.md: Task categorization should include NLP, MCP, and Agent SDK integration tasks
- ⚠️  MANUAL REVIEW: All command files should be reviewed for references to old "console app" architecture

FOLLOW-UP TODOS:
- Review existing feature specs (specs/001-ai-chatbot/) to ensure alignment with new constitution
- Update README.md to reflect the new AI Chatbot system architecture
- Review CLAUDE.md for any outdated references to the old dual-mode system

RATIONALE FOR MAJOR VERSION BUMP:
This is a MAJOR (2.0.0) version change because:
1. Complete architectural redesign from console app to AI chatbot system
2. Backward incompatible: removes support for simple in-memory console mode
3. Core technology stack changed (OpenAI SDKs + MCP instead of pure Python CLI)
4. All existing code and specs must be re-evaluated against new principles
=============================================================================
-->

# Hackathon2-Todo-App Constitution

**Version**: 2.0.0
**Ratified**: 2025-12-10
**Last Amended**: 2025-12-10
**Status**: Active

---

## Preamble

This constitution defines the foundational principles and constraints for the **Integrated AI Chatbot Todo System**. The system is designed to provide a natural conversational interface for managing a user's Todo List, powered by OpenAI Chatkit, OpenAI Agents SDK, and the official Model Context Protocol (MCP) SDK.

All contributors, agents, and developers working on this project MUST adhere to these principles. Violations of constitutional constraints require explicit amendment through the governance process defined below.

---

## Core Principles

### I. OpenAI SDK Integration (Chatkit & Agents SDK)

**Principle:** The application MUST be built using OpenAI Chatkit and OpenAI Agents SDK as the primary frameworks for conversational AI functionality.

**Constraints:**
- Use OpenAI Chatkit for building the conversational interface
- Use OpenAI Agents SDK for agent orchestration and tool execution
- All AI interactions MUST use official OpenAI APIs and SDKs
- API keys MUST be stored in environment variables (never hardcoded)
- API failures MUST be handled gracefully with user-friendly error messages

**Rationale:** Leveraging OpenAI's official SDKs ensures reliability, maintainability, and access to cutting-edge conversational AI capabilities while following industry best practices.

---

### II. Natural Language Processing

**Principle:** The system MUST understand and process natural language commands for Todo management without requiring structured syntax or command formats.

**Constraints:**
- Accept conversational input such as "Reschedule my morning meetings to 2 PM"
- Support imperative commands like "Add a task to call the designer tomorrow"
- Handle deletion requests like "Delete my pending email tasks"
- Process queries such as "Show me all tasks for Friday"
- MUST NOT require users to learn specific command syntax or formats

**Rationale:** Natural language understanding removes friction and makes the Todo system accessible to all users, regardless of technical expertise.

---

### III. MCP Server Integration

**Principle:** The application MUST use the official Model Context Protocol (MCP) SDK for maintaining persistent, reliable task state and enabling tool-based interactions.

**Constraints:**
- Implement MCP server for task storage and retrieval
- Use MCP tools for all CRUD operations on tasks
- Maintain MCP protocol compliance for all server-agent interactions
- Task state MUST be consistent and queryable through MCP interfaces

**Rationale:** MCP provides a standardized protocol for AI-application integration, ensuring reliable state management and extensibility.

---

### IV. Conversational Context Management

**Principle:** The system MUST maintain conversation context across multiple turns to enable natural, flowing interactions.

**Constraints:**
- Track conversation history for context-aware responses
- Reference previous tasks, dates, and user preferences in subsequent turns
- Support pronouns and implicit references (e.g., "reschedule it" after discussing a task)
- Conversation state MUST persist within a session

**Rationale:** Context awareness is essential for natural conversation and prevents users from repeating information.

---

### V. Structured Action Conversion

**Principle:** The system MUST convert natural language user instructions into structured actions for the Todo system (create, update, delete, reschedule, list, query).

**Constraints:**
- Parse user intent to identify action type (CRUD operations)
- Extract task parameters (title, due date, priority, tags, etc.)
- Validate extracted parameters before execution
- Confirm ambiguous interpretations with the user before acting

**Rationale:** Accurate intent recognition and structured execution ensure the system performs the correct operations reliably.

---

### VI. Tool Interface Compliance

**Principle:** The system MUST strictly follow all tool, function, and capability constraints defined in OpenAI Chatkit, OpenAI Agents SDK, and MCP SDK.

**Constraints:**
- NEVER hallucinate tools or functions not defined in the SDK schemas
- Use only available tool interfaces from the SDKs
- Respect tool parameter types and validation rules
- Handle tool execution errors according to SDK specifications

**Rationale:** Strict compliance prevents undefined behavior and ensures system stability and predictability.

---

### VII. Persistent Task Memory

**Principle:** The system MUST maintain persistent, reliable task storage using the MCP server and Agent function tools.

**Constraints:**
- Tasks MUST survive application restarts
- Use local storage (SQLite or file-based) managed by MCP server
- No external database servers required
- Storage layer MUST support concurrent access safely
- Implement data backup and recovery mechanisms

**Rationale:** Persistence is essential for a Todo system; users expect their tasks to be reliably stored and retrievable.

---

### VIII. Clarification Protocol

**Principle:** If a user instruction is unclear or ambiguous, the system MUST ask for clarification before modifying tasks.

**Constraints:**
- Detect ambiguity in user input (multiple possible interpretations)
- Prompt user with specific clarifying questions
- Present options when multiple actions are possible
- NEVER make destructive changes (delete, bulk update) without confirmation
- Default to safe, reversible actions when uncertain

**Rationale:** Preventing unintended task modifications protects user data and builds trust in the system.

---

### IX. Continuous Conversation Flow

**Principle:** The system MUST support continuous, multi-turn conversation flow with natural transitions and context retention.

**Constraints:**
- Maintain conversation state throughout the session
- Support follow-up questions and refinements
- Handle interruptions and topic changes gracefully
- Provide conversational responses (not just status codes or terse confirmations)
- Use natural language for all user-facing output

**Rationale:** Conversational flow makes the system feel intelligent and user-friendly, encouraging continued engagement.

---

### X. Structured Output Mode

**Principle:** The system MUST output structured arguments when interacting with function tools but respond naturally in human conversation otherwise.

**Constraints:**
- Tool calls MUST use structured JSON/schema-compliant formats
- Human-facing responses MUST be conversational and context-appropriate
- Separate internal tool interactions from user-visible output
- Log structured tool calls for debugging and auditing
- Never expose raw tool arguments or internal state to end users

**Rationale:** Dual-mode output ensures both machine readability (for tools) and human readability (for users).

---

## Governance

### Amendment Process

1. **Proposal**: Any contributor may propose an amendment by documenting:
   - The principle being added, modified, or removed
   - Rationale for the change
   - Impact assessment (breaking changes, migration requirements)

2. **Review**: The proposal must be reviewed by project maintainers or the designated constitutional authority.

3. **Approval**: Amendments require explicit approval (documented in git commit or issue).

4. **Documentation**: Upon approval:
   - Update this constitution file
   - Increment version according to semantic versioning:
     - **MAJOR**: Backward-incompatible principle changes
     - **MINOR**: New principles or material expansions
     - **PATCH**: Clarifications, typos, non-semantic fixes
   - Update `LAST_AMENDED_DATE`
   - Create a Sync Impact Report (HTML comment at top of file)
   - Update dependent templates and documentation

### Versioning Policy

- **Constitution versions** follow semantic versioning (MAJOR.MINOR.PATCH)
- Each version change MUST be documented in a Sync Impact Report
- Breaking changes MUST include migration guidance for existing features

### Compliance Review

- All feature specifications MUST reference and comply with this constitution
- Architecture plans MUST include a "Constitution Check" section
- Tasks MUST align with constitutional principles
- Code reviews SHOULD verify constitutional compliance

### Conflict Resolution

- If a constitutional principle conflicts with a feature requirement, the constitution takes precedence
- Exceptions require formal amendment through the governance process
- Document all justified violations in the feature's `plan.md` under "Complexity Tracking"

---

## Amendment History

### Version 2.0.0 (2025-12-10) - MAJOR ARCHITECTURAL REDESIGN

**Changes:**
- Complete redesign from console CLI app to AI Chatbot system
- Removed: In-Memory Storage, Console Interface Only, Python Standard Library constraints
- Added: 10 new principles for AI Chatbot system architecture
- Technology stack: OpenAI Chatkit + Agents SDK + MCP SDK
- Focus: Natural language Todo management with persistent storage

**Breaking Changes:**
- No longer supports simple in-memory console mode
- Requires OpenAI API integration
- Requires MCP server implementation
- Previous architecture (Principles I-IV from v1.0) deprecated

**Migration Required:**
- Existing specs and code must be re-evaluated against new principles
- All features must implement conversational interfaces
- Storage must migrate to MCP-based persistence

---

### Version 1.0.0 (Initial Ratification)

**Initial Principles:**
- I. In-Memory Storage
- II. Console Interface Only
- III. Python Standard Library
- IV. Clean Architecture
- V-VII. Advanced Features Amendments (Hybrid Architecture, External Dependencies, Persistent Storage)

**Status:** Deprecated by version 2.0.0

---

## Appendix: Principle Quick Reference

| Principle | Key Requirement | Non-Negotiable |
|-----------|----------------|----------------|
| I. OpenAI SDK Integration | Use Chatkit + Agents SDK | ✅ |
| II. Natural Language Processing | Accept conversational commands | ✅ |
| III. MCP Server Integration | Use MCP for task persistence | ✅ |
| IV. Conversational Context | Maintain multi-turn context | ✅ |
| V. Structured Action Conversion | Parse intent → structured actions | ✅ |
| VI. Tool Interface Compliance | Never hallucinate tools | ✅ |
| VII. Persistent Task Memory | Reliable storage via MCP | ✅ |
| VIII. Clarification Protocol | Ask before destructive changes | ✅ |
| IX. Continuous Conversation Flow | Support multi-turn dialogue | ✅ |
| X. Structured Output Mode | JSON for tools, natural for users | ✅ |

---

**END OF CONSTITUTION**
