# Research Document: AI Chatbot Todo Manager

**Feature**: Integrated AI Chatbot for Todo Management
**Branch**: 001-ai-chatbot
**Date**: 2025-12-10
**Phase**: 0 (Research & Discovery)

## Executive Summary

This document consolidates research findings for building a conversational AI todo manager using OpenAI ChatKit, OpenAI Agents SDK, and MCP (Model Context Protocol). All technologies are officially supported, production-ready solutions released in 2025.

---

## 1. OpenAI ChatKit

### Decision
Use **OpenAI ChatKit** for the conversational interface layer.

### Rationale
- **Official OpenAI product** (GA since March 2025)
- Drop-in chat solution with pre-built UI components
- Supports both streaming (SSE) and JSON responses
- Framework-agnostic with official Python SDK (chatkit-python)
- Built-in session and thread management
- FastAPI integration examples available

### Implementation Details
```python
# Installation
pip install openai-chatkit  # Requires Python >=3.10

# Basic Integration
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse

app = FastAPI()

@app.post("/chatkit")
async def chatkit_endpoint(request: Request):
    # Handle chat requests with streaming or JSON responses
    pass
```

### Key Features
- Single POST endpoint architecture
- File upload support
- Session persistence
- Real-time streaming responses
- Thread-based conversation organization

### Alternatives Considered
- **Gradio ChatInterface**: Too opinionated, less control over UI
- **Custom WebSocket implementation**: More work, no session management
- **Chainlit**: Good alternative but ChatKit is official OpenAI product

### Resources
- Documentation: https://platform.openai.com/docs/guides/chatkit
- Python SDK: https://openai.github.io/chatkit-python/
- Examples: https://github.com/openai/openai-chatkit-advanced-samples

---

## 2. OpenAI Agents SDK

### Decision
Use **OpenAI Agents SDK** as the core agent framework.

### Rationale
- **Official OpenAI framework** (Released March 2025)
- Production-ready, successor to Swarm
- Simple decorator-based tool definition
- Built-in guardrails and validation
- Automatic session management
- Native tool calling support
- Excellent observability (Logfire, AgentOps integration)

### Implementation Details
```python
# Installation
pip install openai-agents  # Requires Python >=3.9

# Basic Agent with Tools
from openai_agents import function_tool, Agent, Runner

@function_tool
def add_task(title: str, datetime: str = None, metadata: dict = None) -> dict:
    """Add a new task to the todo list"""
    # Implementation
    return {"task_id": "123", "status": "created"}

@function_tool
def list_tasks(filter: dict = None) -> list:
    """List tasks with optional filtering"""
    # Implementation
    return [{"id": "123", "title": "Example"}]

# Create agent
todo_agent = Agent(
    name="TodoManagerAgent",
    instructions="You are a helpful assistant that manages todo tasks...",
    tools=[add_task, list_tasks, update_task, delete_task]
)

# Run
response = Runner.run(todo_agent, "Add a task to call John tomorrow")
```

### Key Features
- **Agents**: LLMs with instructions and tools
- **Tool Calling**: `@function_tool` decorator
- **Handoffs**: Agent-to-agent delegation
- **Guardrails**: Input/output validation
- **Sessions**: Automatic conversation history
- **Tracing**: Built-in observability

### Alternatives Considered
- **LangChain**: Too heavyweight, more complex
- **Haystack**: Good but less integrated with OpenAI
- **Custom OpenAI API calls**: No agent abstraction, manual session management

### Resources
- Documentation: https://openai.github.io/openai-agents-python/
- GitHub: https://github.com/openai/openai-agents-python
- PyPI: https://pypi.org/project/openai-agents/

---

## 3. MCP (Model Context Protocol) SDK

### Decision
Use **MCP SDK** for standardized tool definitions and todo storage.

### Rationale
- **Open protocol by Anthropic** (Spec: 2025-06-18)
- Standardized tool/resource definitions
- JSON Schema-based validation
- Native integration with OpenAI Agents SDK
- Multiple transport types (stdio, SSE, HTTP)
- Future-proof with open standard

### Implementation Details
```python
# Installation
pip install mcp

# Tool Definition
from mcp import types

add_task_tool = types.Tool(
    name="add_task",
    description="Add a new task to the todo list",
    inputSchema={
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "Task title"},
            "datetime": {"type": "string", "description": "Due date/time (ISO 8601)"},
            "metadata": {
                "type": "object",
                "description": "Additional task metadata (priority, tags, etc.)"
            }
        },
        "required": ["title"]
    },
    outputSchema={
        "type": "object",
        "properties": {
            "task_id": {"type": "string"},
            "status": {"type": "string"}
        }
    }
)

# Server Registration
@server.list_tools()
async def list_tools():
    return [add_task_tool, update_task_tool, delete_task_tool, list_tasks_tool]
```

### Key Features
- Standardized tool contracts
- Automatic input/output validation
- Works seamlessly with Agents SDK
- Resource management (prompts, context)
- Multiple language SDKs (Python, TypeScript, C#, PHP)

### Integration with OpenAI Agents SDK
```python
from openai_agents import Agent
from mcp.client import MCPClient

# Create MCP client
mcp_client = MCPClient("stdio://todo-mcp-server")

# Create agent with MCP tools
agent = Agent(
    name="TodoAgent",
    tools=mcp_client.list_tools()
)
```

### Alternatives Considered
- **Custom Tool Protocol**: Reinventing the wheel, no validation
- **Function Calling Only**: No standardization, harder to maintain
- **GraphQL for Tools**: Over-engineered for tool definitions

### Resources
- Specification: https://modelcontextprotocol.io/specification/2025-06-18
- Python SDK: https://github.com/modelcontextprotocol/python-sdk
- Integration: https://openai.github.io/openai-agents-python/mcp/

---

## 4. Date/Time Parsing

### Decision
Use **dateparser** library for natural language date/time extraction.

### Rationale
- Supports 200+ language locales
- Automatic language detection
- Handles relative dates ("tomorrow", "next Monday", "in 2 days")
- Timezone aware parsing
- Active maintenance (latest: June 2025)
- 47% usage increase over past 2 years

### Implementation Details
```python
# Installation
pip install dateparser  # Requires Python >=3.8
# Optional: pip install dateparser[calendars]  # For Persian, Hijri support

# Usage Examples
import dateparser
from datetime import datetime

# Relative dates
dt1 = dateparser.parse("tomorrow at 5pm")
dt2 = dateparser.parse("next Monday")
dt3 = dateparser.parse("in 2 days")

# Natural language
dt4 = dateparser.parse("1 week and one day ago")

# Multilingual
dt5 = dateparser.parse("کل شام 5 بجے", languages=['ur'])  # Urdu: tomorrow evening 5pm

# Timezone aware
dt6 = dateparser.parse("August 14, 2025 EST")

# With settings
from dateparser import parse
dt7 = parse("tomorrow", settings={
    'RELATIVE_BASE': datetime(2025, 12, 10),
    'TIMEZONE': 'UTC'
})
```

### Key Features
- Automatic language detection
- Fuzzy date parsing
- Timezone support
- Calendar system support (Gregorian, Persian, Hijri)
- Relative date handling
- Custom base date for testing

### Alternatives Considered
- **parsedatetime**: Good but requires manual language config
- **python-dateutil**: No natural language support
- **maya**: Discontinued, not actively maintained

### Resources
- Documentation: https://dateparser.readthedocs.io/
- PyPI: https://pypi.org/project/dateparser/

---

## 5. Bilingual Support (English & Urdu)

### Decision
Use **language detection + OpenAI multilingual models** with **LughaatNLP** for Urdu-specific processing.

### Rationale
- OpenAI models (GPT-4) natively support Urdu
- LughaatNLP provides Urdu-specific NLP tools if needed
- Simpler than maintaining separate models
- Unified conversation context across languages

### Implementation Details
```python
# Primary Approach: OpenAI Native Multilingual Support
from openai_agents import Agent

agent = Agent(
    name="BilingualTodoAgent",
    instructions="""You are a helpful todo manager assistant.
    You can communicate in English and Urdu (اردو).
    Always respond in the same language the user uses.

    Examples:
    - User: "Add a task to call John" → Respond in English
    - User: "کل کے لیے کام شامل کریں" → Respond in Urdu
    """,
    tools=[add_task, list_tasks, update_task, delete_task]
)

# Optional: Explicit Language Detection (if needed for routing)
from langdetect import detect

def detect_language(text):
    try:
        lang = detect(text)
        return 'ur' if lang == 'ur' else 'en'
    except:
        return 'en'  # Default to English

# Optional: LughaatNLP for Urdu-specific NER (if needed)
# pip install LughaatNLP
from LughaatNLP import Lughat

lughat = Lughat()

def extract_urdu_entities(text):
    """Extract Urdu-specific entities if needed"""
    tokens = lughat.tokenize(text)
    ner = lughat.ner(text)
    return ner
```

### Key Features
- GPT-4 natively understands Urdu
- No separate translation layer needed
- Maintains conversation context
- Seamless language switching

### When to Use LughaatNLP
- **Entity extraction**: If OpenAI struggles with Urdu task titles
- **Text normalization**: Handling Urdu script variations
- **POS tagging**: For advanced Urdu parsing
- **Spell checking**: Urdu text validation

### Installation (Optional)
```bash
pip install LughaatNLP  # All-in-one Urdu NLP toolkit
# OR
pip install urduhack    # Alternative Urdu NLP library
# OR
pip install langdetect  # Just language detection
```

### Alternatives Considered
- **Separate Models**: Too complex, harder to maintain context
- **Translation Layer**: Adds latency, loses nuance
- **Rasa Framework**: Overkill for this use case

### Resources
- LughaatNLP: https://pypi.org/project/LughaatNLP/
- Multilingual Chatbots: https://www.smartling.com/blog/multilingual-chatbots
- OpenAI Multilingual: https://platform.openai.com/docs/guides/chat

---

## 6. Storage Solution

### Decision
Use **SQLite** with optional JSON backup for local todo storage.

### Rationale
- Lightweight, no server setup required
- ACID compliance for data integrity
- Built into Python (no external dependencies)
- Easy to integrate with MCP server
- Can export to JSON for portability

### Implementation Details
```python
import sqlite3
import json
from datetime import datetime

class TodoStorage:
    def __init__(self, db_path="todos.db"):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()

    def create_tables(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                due_time TEXT,
                priority TEXT DEFAULT 'medium',
                status TEXT DEFAULT 'incomplete',
                metadata TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.conn.commit()

    def add_task(self, title, datetime_str=None, metadata=None):
        cursor = self.conn.execute(
            "INSERT INTO tasks (title, due_date, metadata) VALUES (?, ?, ?)",
            (title, datetime_str, json.dumps(metadata or {}))
        )
        return cursor.lastrowid

    def export_to_json(self, filepath="todos.json"):
        """Export all tasks to JSON for backup"""
        cursor = self.conn.execute("SELECT * FROM tasks")
        tasks = cursor.fetchall()
        with open(filepath, 'w') as f:
            json.dump(tasks, f, indent=2)
```

### Alternatives Considered
- **JSON files only**: No querying capabilities, race conditions
- **PostgreSQL**: Overkill for local app
- **Redis**: Good for caching but not primary storage

---

## 7. Architecture Pattern

### Decision
Use **3-Layer Architecture** with MCP as middleware.

### Layers
1. **Presentation Layer**: ChatKit UI (CLI or Web)
2. **Agent Layer**: OpenAI Agents SDK
3. **Data Layer**: MCP Server + SQLite

### Rationale
- Clear separation of concerns
- MCP provides standardized tool interface
- Easy to test each layer independently
- Can swap storage without changing agent
- Future-proof for multi-agent scenarios

### Data Flow
```
User Input (ChatKit)
    ↓
OpenAI Agent (intent parsing, tool selection)
    ↓
MCP Server (tool execution)
    ↓
SQLite Storage (persistence)
    ↓
MCP Server (response)
    ↓
OpenAI Agent (natural language response)
    ↓
ChatKit UI (display to user)
```

---

## 8. Testing Strategy

### Decision
Use **pytest** with **unittest.mock** for unit tests and **integration tests** for end-to-end flows.

### Test Coverage
1. **Unit Tests**:
   - MCP tool functions (add_task, update_task, etc.)
   - Date parsing logic
   - SQLite storage operations

2. **Integration Tests**:
   - Agent + MCP tool integration
   - Full conversation flows
   - Bilingual scenarios

3. **Contract Tests**:
   - MCP tool schema validation
   - Input/output type checking

### Implementation
```python
# pytest + pytest-asyncio
pip install pytest pytest-asyncio pytest-mock

# Test example
import pytest
from unittest.mock import Mock

@pytest.mark.asyncio
async def test_add_task_tool():
    storage = Mock()
    storage.add_task.return_value = "task-123"

    result = await add_task(
        title="Call John",
        datetime="2025-12-11T15:00:00",
        storage=storage
    )

    assert result["task_id"] == "task-123"
    storage.add_task.assert_called_once()
```

---

## 9. Development Environment

### Requirements
- **Python**: 3.10+ (for ChatKit compatibility)
- **OpenAI API Key**: Required for agent operations
- **Node.js**: Optional (only if using ChatKit frontend)

### Installation Commands
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install openai-chatkit openai-agents mcp dateparser
pip install fastapi uvicorn  # For web interface
pip install pytest pytest-asyncio pytest-mock  # For testing

# Optional
pip install LughaatNLP  # Urdu support
pip install python-dotenv  # Environment variables
```

### Environment Variables
```bash
# .env file
OPENAI_API_KEY=sk-...
DATABASE_PATH=todos.db
MCP_SERVER_PORT=3000
CHATKIT_ENDPOINT=/chatkit
LOG_LEVEL=INFO
```

---

## 10. Deployment Considerations

### Local Deployment
- Single Python process
- SQLite database file
- CLI or local web server (FastAPI)

### Production Deployment (Future)
- Docker container
- PostgreSQL for multi-user
- Redis for session management
- Load balancer for scaling
- API rate limiting

---

## Summary of Decisions

| Component | Technology | Reason |
|-----------|-----------|--------|
| Agent Framework | OpenAI Agents SDK | Official, production-ready, easy tool integration |
| Tool Protocol | MCP SDK | Standardized, future-proof, integrates with Agents |
| UI Layer | OpenAI ChatKit | Official drop-in chat solution |
| Date Parsing | dateparser | Best NLP date parsing, multilingual |
| Bilingual Support | OpenAI Native + LughaatNLP (optional) | GPT-4 handles Urdu natively |
| Storage | SQLite | Lightweight, local, ACID compliant |
| Testing | pytest | Industry standard for Python |
| API Framework | FastAPI | Modern, async, OpenAPI docs |

---

## Next Steps

1. **Phase 1**: Design data model and MCP tool contracts
2. **Phase 2**: Implement MCP server with SQLite storage
3. **Phase 3**: Create OpenAI agent with tool definitions
4. **Phase 4**: Integrate ChatKit UI layer
5. **Phase 5**: Add bilingual support and date parsing
6. **Phase 6**: Testing and refinement

---

## References

- [OpenAI ChatKit Documentation](https://platform.openai.com/docs/guides/chatkit)
- [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/)
- [MCP Specification](https://modelcontextprotocol.io/specification/2025-06-18)
- [dateparser Documentation](https://dateparser.readthedocs.io/)
- [LughaatNLP](https://pypi.org/project/LughaatNLP/)
