# Quick Start Guide: AI Chatbot Todo Manager

**Feature**: Integrated AI Chatbot for Todo Management
**Branch**: 001-ai-chatbot
**Date**: 2025-12-10

## Prerequisites

- Python 3.13 or higher
- OpenAI API key
- Internet connectivity (for OpenAI API calls)
- Git (for cloning the repository)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Hackathon2-Todo-App
git checkout 001-ai-chatbot
```

### 2. Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
# Install chatbot dependencies
pip install -r src/requirements-chatbot.txt

# Dependencies include:
# - openai-chatkit
# - openai-agents
# - openai-mcp-sdk
# - openai
# - fastapi
# - uvicorn
# - python-dateutil
# - pytest (for testing)
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```bash
# .env file
OPENAI_API_KEY=sk-your-api-key-here
CHATBOT_HOST=localhost
CHATBOT_PORT=8000
DATABASE_PATH=tasks.db
```

**Important**: Never commit `.env` file to version control. It's already in `.gitignore`.

To get an OpenAI API key:
1. Visit https://platform.openai.com/api-keys
2. Sign up or log in
3. Create a new API key
4. Copy and paste into `.env` file

### 5. Initialize Database

```bash
# Run database initialization script
python -m src.models.database
```

This creates the SQLite database with the tasks schema.

## Running the Application

### Option 1: AI Chatbot Mode (New Feature)

```bash
# Start the AI chatbot server
python src/chatbot_main.py

# Server will start at http://localhost:8000
# Open your browser and navigate to http://localhost:8000
```

**Expected output**:
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://localhost:8000 (Press CTRL+C to quit)
```

### Option 2: Original Console Mode (Still Available)

```bash
# Run the original console app (no dependencies required)
python src/main.py
```

This runs the original in-memory todo app with menu-based interface.

## Usage Examples

### AI Chatbot Natural Language Commands

Once the chatbot is running, try these commands:

**Creating Tasks**:
- "Add a task to buy groceries"
- "Remind me to call John tomorrow at 3 PM"
- "Create a task to prepare presentation for Monday's meeting"

**Viewing Tasks**:
- "What's on my todo list?"
- "What do I have tomorrow?"
- "Show me all completed tasks"
- "Do I have any meetings today?"

**Updating Tasks**:
- "Reschedule my morning meetings to 2 PM"
- "Change the grocery task to 'buy groceries and pick up dry cleaning'"
- "Mark my presentation task as done"
- "Add a note to my meeting: bring laptop"

**Deleting Tasks**:
- "Delete the grocery task"
- "Clear all my finished tasks"
- "Remove the last task I added"

### Context-Aware Conversations

The chatbot remembers recent context:

```
You: Add a task to call John
Bot: ✓ Created task: "Call John"

You: Make that tomorrow at 10 AM
Bot: ✓ Updated task "Call John" with due date: 2025-12-11 10:00
```

## Testing

### Run Unit Tests

```bash
# Run all tests
pytest tests/

# Run specific test suites
pytest tests/unit/                    # Unit tests
pytest tests/integration/             # Integration tests
pytest tests/contract/                # MCP contract tests

# Run with coverage
pytest --cov=src tests/
```

### Run Manual Tests

```bash
# Test MCP tools directly
python -m src.mcp.todo_tools

# Test agent without UI
python -m src.agent.todo_agent

# Test database layer
python -m src.models.task_model
```

## Troubleshooting

### Issue: OpenAI API Error

**Symptom**: `AuthenticationError` or `RateLimitError`

**Solution**:
1. Verify `.env` file has correct `OPENAI_API_KEY`
2. Check API key is active at https://platform.openai.com/api-keys
3. Ensure you have API credits available
4. Check rate limits (free tier has lower limits)

### Issue: Database Locked

**Symptom**: `sqlite3.OperationalError: database is locked`

**Solution**:
1. Close all other connections to `tasks.db`
2. Restart the chatbot server
3. If persistent, delete `tasks.db` and reinitialize

### Issue: Port Already in Use

**Symptom**: `OSError: [Errno 98] Address already in use`

**Solution**:
```bash
# Find process using port 8000
# On Windows:
netstat -ano | findstr :8000
taskkill /PID <process-id> /F

# On macOS/Linux:
lsof -ti:8000 | xargs kill -9

# Or change port in .env file
CHATBOT_PORT=8080
```

### Issue: Import Errors

**Symptom**: `ModuleNotFoundError: No module named 'openai_chatkit'`

**Solution**:
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r src/requirements-chatbot.txt

# Verify installation
pip list | grep openai
```

## Project Structure

```
Hackathon2-Todo-App/
├── src/
│   ├── todo_app.py          # Original console app
│   ├── main.py              # Console entry point
│   ├── chatbot_main.py      # AI chatbot entry point
│   ├── models/              # Database layer
│   ├── mcp/                 # MCP tool layer
│   ├── agent/               # Agent orchestration
│   └── chatkit/             # Web interface
├── tests/                   # Test suites
├── specs/                   # Feature specifications
├── .env                     # Environment variables (create this)
├── tasks.db                 # SQLite database (auto-created)
└── requirements-chatbot.txt # Chatbot dependencies
```

## Configuration Options

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | (required) | Your OpenAI API key |
| `CHATBOT_HOST` | `localhost` | Server host address |
| `CHATBOT_PORT` | `8000` | Server port number |
| `DATABASE_PATH` | `tasks.db` | SQLite database file path |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `MAX_CONTEXT_LENGTH` | `10` | Number of messages to keep in context |

### Agent Configuration

Edit `src/agent/todo_agent.py` to customize:
- Agent instructions and personality
- Temperature (creativity vs consistency)
- Max tokens per response
- Tool timeout settings

## Next Steps

1. **Explore the Chatbot**: Try various natural language commands
2. **Check the Code**: Review implementation in `src/agent/` and `src/mcp/`
3. **Run Tests**: Ensure everything works with `pytest tests/`
4. **Read the Spec**: See `specs/001-ai-chatbot/spec.md` for full requirements
5. **Contribute**: Follow the implementation plan in `specs/001-ai-chatbot/plan.md`

## API Documentation

Once the server is running:
- **OpenAPI Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **ChatKit Endpoint**: POST http://localhost:8000/chatkit

## Getting Help

- **Feature Spec**: `specs/001-ai-chatbot/spec.md`
- **Implementation Plan**: `specs/001-ai-chatbot/plan.md`
- **Data Models**: `specs/001-ai-chatbot/data-model.md`
- **Research Notes**: `specs/001-ai-chatbot/research.md`
- **Issues**: Submit bugs/requests to the project repository

## Security Notes

- Never commit `.env` file or API keys to version control
- Rotate API keys regularly
- Use environment variables for all secrets
- Keep dependencies updated: `pip list --outdated`
- Review OpenAI's usage policies: https://openai.com/policies

## Performance Tips

- Use streaming responses for better UX (enabled by default)
- Limit context length to reduce token usage
- Cache common queries if needed
- Monitor API costs in OpenAI dashboard
- Consider rate limiting for production use

---

**Ready to Start?** Run `python src/chatbot_main.py` and start chatting with your AI todo assistant!
