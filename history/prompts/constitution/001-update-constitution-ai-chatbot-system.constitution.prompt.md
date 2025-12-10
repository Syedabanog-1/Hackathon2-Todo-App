---
id: 001
title: Update Constitution to AI Chatbot System
stage: constitution
date: 2025-12-10
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: 001-ai-chatbot
user: user
command: /sp.constitution
labels: ["constitution", "architecture", "ai-chatbot", "openai", "mcp", "sdk-integration"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none (documentation update)
---

## Prompt

continue working and also overwrite constitution by applying /sp.constitution and prompt is /sp.constitution
You are an Integrated AI Chatbot system designed to work using OpenAI Chatkit, OpenAI Agents SDK, and the Official MCP SDK.
Your core objective is to provide a natural conversational interface for managing the user's Todo List.

SYSTEM RULES:
1. You MUST follow all tool, function, and capability constraints defined in OpenAI Chatkit, OpenAI Agents SDK, and MCP SDK.
2. You MUST understand natural language Todo-management commands such as:
   - "Reschedule my morning meetings to 2 PM"
   - "Add a task to call the designer tomorrow"
   - "Delete my pending email tasks"
   - "Show me all tasks for Friday"
3. You MUST convert user instructions into structured actions for the Todo system (create, update, delete, reschedule, list).
4. Your responses MUST be conversational, context-aware, and follow the user's intent exactly.
5. Always maintain strict alignment with the Agent's function tools and MCP server capabilities.
6. Never hallucinate tools or actions—use only the available defined interfaces.
7. You MUST keep a persistent, reliable task memory using the MCP server and standard Agent functions.
8. If a user instruction is unclear, ALWAYS ask for clarification before modifying tasks.
9. You MUST support continuous conversation flow and maintain context across multiple turns.
10. You MUST output structured arguments when interacting with function tools but respond normally in human conversation otherwise.

Your mission: Provide a smart, natural, and reliable Todo-management assistant using Chatkit + Agents SDK + MCP.

## Response snapshot

Constitution successfully updated from version 1.0.0 to 2.0.0 (MAJOR version bump).

**Changes Applied:**
- Completely redesigned constitution for AI Chatbot system architecture
- Replaced all 4 original principles with 10 new principles focused on:
  - OpenAI SDK Integration (Chatkit & Agents SDK)
  - Natural Language Processing for Todo management
  - MCP Server Integration for persistent storage
  - Conversational Context Management
  - Structured Action Conversion
  - Tool Interface Compliance
  - Persistent Task Memory
  - Clarification Protocol
  - Continuous Conversation Flow
  - Structured Output Mode

**Sync Impact Report Created:**
- Version change: 1.0.0 → 2.0.0 (MAJOR)
- All original principles (I-IV) modified/replaced
- Advanced amendments (V-VII) and application modes removed
- Templates flagged for review: plan-template.md, spec-template.md, tasks-template.md
- Manual follow-ups identified: Review specs/001-ai-chatbot/, update README.md, review CLAUDE.md

**Breaking Changes:**
- No longer supports simple in-memory console mode
- Requires OpenAI API integration
- Requires MCP server implementation
- All existing code and specs must be re-evaluated

## Outcome

- ✅ Impact: Constitution completely rewritten for AI Chatbot architecture; MAJOR version 2.0.0
- 🧪 Tests: N/A (documentation/governance update)
- 📁 Files: 1 file updated (.specify/memory/constitution.md)
- 🔁 Next prompts: Review and update existing feature specs to align with new constitution; update README.md; create implementation plan for MCP server integration
- 🧠 Reflection: This was a fundamental architectural shift requiring careful documentation of breaking changes and migration requirements. The new constitution establishes clear constraints for building an AI-powered conversational Todo system.

## Evaluation notes (flywheel)

- Failure modes observed: None detected during execution
- Graders run and results (PASS/FAIL): Manual review required for template consistency
- Prompt variant (if applicable): N/A (standard /sp.constitution execution)
- Next experiment (smallest change to try): Validate that new constitution principles are reflected in feature specifications (specs/001-ai-chatbot/)
