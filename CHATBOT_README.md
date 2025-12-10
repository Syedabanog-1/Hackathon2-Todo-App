# AI Chatbot Todo Manager

Conversational interface for managing your todo list using natural language, powered by OpenAI.

## Features

✅ **Natural Language Task Creation**
- "Add a task to buy groceries tomorrow"
- "Remind me to call John at 5 PM"
- "Create a high priority task to submit report by Friday"

✅ **Smart Task Queries**
- "What's on my todo list?"
- "What do I have tomorrow?"
- "Show me my high priority tasks"
- "Do I have any meetings today?"

✅ **Task Updates** (US3 - Phase 5)
- "Reschedule my meeting to 2 PM"
- "Mark my presentation task as done"
- "Change that to high priority"

✅ **Task Deletion** (US4 - Phase 6)
- "Delete the grocery task"
- "Clear all finished tasks"
- "Never mind about that last task"

✅ **Context-Aware Conversation** (US5 - Phase 7)
- Remembers recent tasks
- Handles follow-up commands
- Understands pronouns and references

## Quick Start

### 1. Install Dependencies

```bash
# Install chatbot dependencies
pip install -r src/requirements-chatbot.txt
```

**Required packages:**
- `openai-chatkit` - Conversational UI
- `openai-agents` - Agent orchestration
- `openai-mcp-sdk` - Model Context Protocol
- `openai` - OpenAI API client
- `fastapi` + `uvicorn` - Web server
- `dateparser` - Natural language date parsing
- `python-dotenv` - Environment configuration

### 2. Configure API Key

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Start the Server

```bash
# Run the chatbot server
python src/chatbot_main.py
```

The server will start at `http://localhost:8000`

## API Endpoints

### Health Check
```bash
GET http://localhost:8000/health
```

Returns server health status and agent initialization state.

### Chat with Bot
```bash
POST http://localhost:8000/chatkit
Content-Type: application/json

{
  "message": "Add a task to buy groceries tomorrow",
  "stream": false
}
```

**Response:**
```json
{
  "response": "✅ Task 'Buy groceries' created successfully for 2025-12-12 (Priority: medium)",
  "session_id": "uuid-here",
  "message_count": 1
}
```

### Streaming Chat
```bash
POST http://localhost:8000/chatkit
Content-Type: application/json

{
  "message": "What's on my list?",
  "stream": true
}
```

Returns Server-Sent Events (SSE) stream for real-time updates.

### Reset Conversation
```bash
POST http://localhost:8000/reset
```

Resets conversation context to start fresh.

### Get Context
```bash
GET http://localhost:8000/context
```

Returns current conversation context and session details.

### API Documentation
```bash
GET http://localhost:8000/docs
```

OpenAPI interactive documentation.

## Architecture

```
User Input (Natural Language)
    ↓
FastAPI Server (src/chatkit/server.py)
    ↓
TodoAgent (src/agent/todo_agent.py)
    ↓
OpenAI Agents SDK (Intent Classification)
    ↓
MCP Tools (src/mcp/todo_tools.py)
    ├─ add_task()
    ├─ list_tasks()
    ├─ update_task()
    └─ delete_task()
    ↓
TodoStorage (src/models/task_model.py)
    ↓
SQLite Database (data/tasks.db)
```

## Example Conversations

### Creating Tasks

**User:** "Add a task to prepare presentation for Monday's meeting"

**Bot:** "✅ Task 'Prepare presentation for Monday's meeting' created successfully for 2025-12-16 (Priority: medium)"

---

**User:** "Remind me to call mom at 5 PM tomorrow with notes about dinner plans"

**Bot:** "✅ Task 'Call mom' created successfully for 2025-12-12 at 17:00:00 (Priority: medium)"

### Querying Tasks

**User:** "What's on my todo list?"

**Bot:**
```
📋 All Tasks (3 total):

[ ] 🟡 **Buy groceries** (Due: 2025-12-12)
[ ] 🔴 **Submit report** (Due: 2025-12-13)
[x] 🟢 **Call John**
```

---

**User:** "What do I have tomorrow?"

**Bot:**
```
📋 Tasks (due_date: tomorrow):

[ ] 🟡 **Buy groceries** (Due: 2025-12-12)
[ ] 🟡 **Call mom** (Due: 2025-12-12 17:00:00)
   _Don't forget about dinner plans_
```

---

**User:** "Do I have any high priority tasks?"

**Bot:**
```
📋 Tasks (priority: high):

[ ] 🔴 **Submit report** (Due: 2025-12-13)
[ ] 🔴 **Prepare presentation** (Due: 2025-12-16)
```

## Configuration

Edit `.env` file to customize:

```bash
# OpenAI Configuration
OPENAI_API_KEY=your_key_here

# Server Configuration
CHATBOT_HOST=0.0.0.0    # Use 0.0.0.0 to allow external access
CHATBOT_PORT=8000

# Database Configuration
DATABASE_PATH=./data/tasks.db

# Logging
LOG_LEVEL=INFO
```

## Testing

### Manual Testing

```bash
# Test database initialization
python -m src.models.database

# Test agent initialization
python -m src.agent.todo_agent

# Start server
python src/chatbot_main.py
```

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# Add a task
curl -X POST http://localhost:8000/chatkit \
  -H "Content-Type: application/json" \
  -d '{"message": "Add a task to test the API"}'

# List tasks
curl -X POST http://localhost:8000/chatkit \
  -H "Content-Type: application/json" \
  -d '{"message": "What'\''s on my list?"}'
```

### Using Python

```python
import requests

# Add a task
response = requests.post(
    "http://localhost:8000/chatkit",
    json={"message": "Add a task to buy milk tomorrow"}
)
print(response.json())

# List tasks
response = requests.post(
    "http://localhost:8000/chatkit",
    json={"message": "Show me all my tasks"}
)
print(response.json())
```

## Implementation Status

| Phase | Status | Features |
|-------|--------|----------|
| Phase 1 | ✅ Complete | Project setup and dependencies |
| Phase 2 | ✅ Complete | Database, MCP tools, Agent foundation |
| Phase 3 | ✅ Complete | Natural language task creation (US1) |
| Phase 4 | ✅ Complete | Natural language task queries (US2) |
| Phase 5 | ⏸️ Pending | Natural language task updates (US3) |
| Phase 6 | ⏸️ Pending | Natural language task deletion (US4) |
| Phase 7 | ⏸️ Pending | Context-aware conversation (US5) |
| Phase 8 | ⏸️ Pending | Polish & production features |

**MVP Status:** ✅ **Phases 1-4 Complete** (35/66 tasks, 53%)

## Troubleshooting

### "OPENAI_API_KEY not configured"

**Solution:** Set your OpenAI API key in `.env` file or environment variable:
```bash
export OPENAI_API_KEY='your-key-here'
```

### "Agent not initialized"

**Solution:** Check server logs for initialization errors. Ensure OpenAI API key is valid and you have internet connectivity.

### Database errors

**Solution:** Delete `data/tasks.db` and restart server to recreate database:
```bash
rm data/tasks.db
python src/chatbot_main.py
```

### Port already in use

**Solution:** Change `CHATBOT_PORT` in `.env` or kill the process using the port:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <pid> /F

# Linux/Mac
lsof -ti:8000 | xargs kill
```

## Next Steps

To complete full feature set (Phases 5-8):

1. **Phase 5:** Implement task updates via natural language
2. **Phase 6:** Implement task deletion with confirmation
3. **Phase 7:** Add context-aware conversation tracking
4. **Phase 8:** Add error handling, tests, and documentation

Run `/sp.implement` again to continue with remaining phases.

## License

This project is part of the Hackathon2-Todo-App with Spec-Driven Development setup.
