# Data Model: AI Chatbot Todo Manager

**Feature**: Integrated AI Chatbot for Todo Management
**Branch**: 001-ai-chatbot
**Date**: 2025-12-10
**Phase**: 1 (Design)

## Overview

This document defines the data models for the AI Chatbot Todo Manager system. The system uses a 3-layer architecture with SQLite storage, MCP tool protocol, and OpenAI Agents SDK for conversation management.

---

## Core Entities

### 1. Task

The primary entity representing a todo item.

**Storage**: SQLite `tasks` table

**Schema**:
```python
class Task:
    id: int                    # Primary key, auto-increment
    title: str                 # Task title (required)
    description: str | None    # Optional detailed description
    due_date: str | None       # ISO 8601 date (YYYY-MM-DD)
    due_time: str | None       # ISO 8601 time (HH:MM:SS)
    priority: str              # "low" | "medium" | "high" (default: "medium")
    status: str                # "incomplete" | "complete" (default: "incomplete")
    metadata: dict | None      # JSON field for extensibility (tags, notes, etc.)
    created_at: str            # ISO 8601 timestamp (auto-generated)
    updated_at: str            # ISO 8601 timestamp (auto-updated)
```

**SQL Definition**:
```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    due_date TEXT,              -- ISO 8601 date
    due_time TEXT,              -- ISO 8601 time
    priority TEXT DEFAULT 'medium' CHECK(priority IN ('low', 'medium', 'high')),
    status TEXT DEFAULT 'incomplete' CHECK(status IN ('incomplete', 'complete')),
    metadata TEXT,              -- JSON blob
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for common queries
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);
CREATE INDEX idx_tasks_priority ON tasks(priority);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);
```

**Validation Rules**:
- `title`: Required, non-empty string, max 200 characters
- `description`: Optional, max 1000 characters
- `due_date`: ISO 8601 format (YYYY-MM-DD) or null
- `due_time`: ISO 8601 format (HH:MM:SS) or null
- `priority`: Must be one of ["low", "medium", "high"]
- `status`: Must be one of ["incomplete", "complete"]
- `metadata`: Valid JSON object or null

**State Transitions**:
```
incomplete → complete  (mark as done)
complete → incomplete  (reopen task)
```

**Business Rules**:
- Cannot delete completed tasks without confirmation
- Past due tasks should be flagged in queries
- Metadata can contain: tags, notes, reminders, categories

---

### 2. ConversationSession

Tracks conversation sessions for context management.

**Storage**: In-memory (OpenAI Agents SDK handles persistence)

**Schema**:
```python
class ConversationSession:
    session_id: str            # UUID
    user_id: str | None        # Optional user identifier
    started_at: str            # ISO 8601 timestamp
    last_activity: str         # ISO 8601 timestamp
    message_count: int         # Number of messages in session
    context: dict              # Session-specific context
        referenced_tasks: list[int]      # Task IDs mentioned recently
        last_action: str | None          # Last performed action
        language: str                    # "en" | "ur"
        pending_clarification: dict | None  # Ambiguous requests
```

**Note**: ConversationSession is managed by OpenAI Agents SDK's built-in session management. We don't persist this to SQLite unless explicit history is needed.

---

### 3. ChatMessage

Individual messages in a conversation (managed by OpenAI Agents SDK).

**Storage**: In-memory (OpenAI Agents SDK)

**Schema**:
```python
class ChatMessage:
    message_id: str            # UUID
    session_id: str            # Foreign key to session
    sender: str                # "user" | "assistant"
    content: str               # Message text
    timestamp: str             # ISO 8601 timestamp
    message_type: str          # "text" | "tool_call" | "tool_result"
    metadata: dict | None      # Tool calls, intent, entities
```

---

### 4. IntentClassification

Internal representation of parsed user intent (transient).

**Storage**: Not persisted (computed at runtime)

**Schema**:
```python
class IntentClassification:
    intent_type: str           # "create" | "read" | "update" | "delete" | "query"
    confidence_score: float    # 0.0 to 1.0
    extracted_entities: dict   # Parsed task attributes
        title: str | None
        description: str | None
        due_date: str | None   # Parsed date
        due_time: str | None   # Parsed time
        priority: str | None
        status: str | None
        filter_criteria: dict | None  # For queries
    ambiguities: list[str]     # Fields needing clarification
    suggested_action: str      # Tool to call
```

---

### 5. TaskEntity

Extracted task information from natural language (transient).

**Storage**: Not persisted (used during tool execution)

**Schema**:
```python
class TaskEntity:
    title: str
    description: str | None
    due_date: str | None       # ISO 8601 date
    due_time: str | None       # ISO 8601 time
    priority: str              # "low" | "medium" | "high"
    status: str                # "incomplete" | "complete"
    metadata: dict | None
```

---

## Entity Relationships

```
User Message
    ↓
[Intent Classification] (transient)
    ↓
[Task Entity] (transient)
    ↓
Task (persisted in SQLite)
    ↓
[MCP Tool Response]
    ↓
Assistant Message
```

**Conversation Flow**:
```
ConversationSession (1) ←→ (N) ChatMessage
ChatMessage (1) ←→ (0..1) IntentClassification
IntentClassification (1) ←→ (0..N) Task (via tool calls)
```

---

## MCP Tool Schemas

### Tool: add_task

**Input Schema**:
```json
{
  "type": "object",
  "properties": {
    "title": {
      "type": "string",
      "description": "Task title (required)",
      "minLength": 1,
      "maxLength": 200
    },
    "description": {
      "type": "string",
      "description": "Optional task description",
      "maxLength": 1000
    },
    "datetime": {
      "type": "string",
      "description": "Due date/time in ISO 8601 format (YYYY-MM-DDTHH:MM:SS) or null",
      "pattern": "^\\d{4}-\\d{2}-\\d{2}(T\\d{2}:\\d{2}:\\d{2})?$"
    },
    "priority": {
      "type": "string",
      "description": "Task priority",
      "enum": ["low", "medium", "high"],
      "default": "medium"
    },
    "metadata": {
      "type": "object",
      "description": "Additional task metadata (tags, notes, etc.)",
      "properties": {
        "tags": {"type": "array", "items": {"type": "string"}},
        "notes": {"type": "string"},
        "category": {"type": "string"}
      }
    }
  },
  "required": ["title"]
}
```

**Output Schema**:
```json
{
  "type": "object",
  "properties": {
    "task_id": {"type": "integer", "description": "ID of created task"},
    "status": {"type": "string", "description": "Creation status", "enum": ["created", "error"]},
    "message": {"type": "string", "description": "Human-readable confirmation"}
  },
  "required": ["task_id", "status", "message"]
}
```

**Example**:
```json
// Input
{
  "title": "Call John",
  "datetime": "2025-12-11T15:00:00",
  "priority": "high",
  "metadata": {"tags": ["phone", "urgent"]}
}

// Output
{
  "task_id": 42,
  "status": "created",
  "message": "Task 'Call John' created successfully for tomorrow at 3:00 PM"
}
```

---

### Tool: update_task

**Input Schema**:
```json
{
  "type": "object",
  "properties": {
    "task_id": {
      "type": "integer",
      "description": "ID of task to update (required)"
    },
    "updates": {
      "type": "object",
      "description": "Fields to update",
      "properties": {
        "title": {"type": "string", "minLength": 1, "maxLength": 200},
        "description": {"type": "string", "maxLength": 1000},
        "datetime": {"type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}(T\\d{2}:\\d{2}:\\d{2})?$"},
        "priority": {"type": "string", "enum": ["low", "medium", "high"]},
        "status": {"type": "string", "enum": ["incomplete", "complete"]},
        "metadata": {"type": "object"}
      }
    }
  },
  "required": ["task_id", "updates"]
}
```

**Output Schema**:
```json
{
  "type": "object",
  "properties": {
    "task_id": {"type": "integer"},
    "status": {"type": "string", "enum": ["updated", "not_found", "error"]},
    "message": {"type": "string"},
    "updated_fields": {"type": "array", "items": {"type": "string"}}
  }
}
```

---

### Tool: delete_task

**Input Schema**:
```json
{
  "type": "object",
  "properties": {
    "task_id": {
      "type": "integer",
      "description": "ID of task to delete (required)"
    },
    "confirm": {
      "type": "boolean",
      "description": "Confirmation required for completed tasks",
      "default": false
    }
  },
  "required": ["task_id"]
}
```

**Output Schema**:
```json
{
  "type": "object",
  "properties": {
    "task_id": {"type": "integer"},
    "status": {"type": "string", "enum": ["deleted", "not_found", "confirmation_required", "error"]},
    "message": {"type": "string"}
  }
}
```

---

### Tool: list_tasks

**Input Schema**:
```json
{
  "type": "object",
  "properties": {
    "filter": {
      "type": "object",
      "description": "Optional filters for task list",
      "properties": {
        "status": {"type": "string", "enum": ["incomplete", "complete", "all"], "default": "all"},
        "priority": {"type": "string", "enum": ["low", "medium", "high"]},
        "due_date_from": {"type": "string", "description": "ISO 8601 date"},
        "due_date_to": {"type": "string", "description": "ISO 8601 date"},
        "search_text": {"type": "string", "description": "Search in title/description"},
        "tags": {"type": "array", "items": {"type": "string"}},
        "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 50}
      }
    }
  }
}
```

**Output Schema**:
```json
{
  "type": "object",
  "properties": {
    "tasks": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": {"type": "integer"},
          "title": {"type": "string"},
          "description": {"type": "string"},
          "due_date": {"type": "string"},
          "due_time": {"type": "string"},
          "priority": {"type": "string"},
          "status": {"type": "string"},
          "metadata": {"type": "object"},
          "created_at": {"type": "string"},
          "updated_at": {"type": "string"}
        }
      }
    },
    "total_count": {"type": "integer", "description": "Total matching tasks"},
    "status": {"type": "string", "enum": ["success", "error"]},
    "message": {"type": "string"}
  }
}
```

---

## Date/Time Handling

### Input Formats (from user)
- Natural language: "tomorrow", "next Monday", "in 2 days"
- Relative: "tomorrow at 5pm", "next week"
- Absolute: "December 15", "2025-12-15"
- Time-only: "at 3pm", "14:00"

### Parsing Pipeline
```
User Input ("tomorrow at 5pm")
    ↓
dateparser.parse()
    ↓
datetime object
    ↓
Split into date and time
    ↓
Store as:
  - due_date: "2025-12-11"
  - due_time: "17:00:00"
```

### Timezone Handling
- All times stored in user's local timezone
- ISO 8601 format for consistency
- No timezone conversion (single-user app)

### Date Parsing Function
```python
import dateparser
from datetime import datetime

def parse_natural_datetime(text: str) -> tuple[str | None, str | None]:
    """
    Parse natural language datetime to ISO 8601 date and time.

    Args:
        text: Natural language datetime (e.g., "tomorrow at 5pm")

    Returns:
        Tuple of (due_date, due_time) in ISO 8601 format
        - due_date: "YYYY-MM-DD" or None
        - due_time: "HH:MM:SS" or None

    Examples:
        "tomorrow at 5pm" → ("2025-12-11", "17:00:00")
        "next Monday" → ("2025-12-16", None)
        "in 2 days" → ("2025-12-12", None)
    """
    if not text:
        return None, None

    dt = dateparser.parse(text, settings={
        'RETURN_AS_TIMEZONE_AWARE': False,
        'PREFER_DATES_FROM': 'future'
    })

    if not dt:
        return None, None

    # Extract date
    due_date = dt.strftime("%Y-%m-%d")

    # Extract time only if explicitly mentioned
    # Check if input contains time keywords
    time_keywords = ['am', 'pm', 'at', ':', 'o\'clock', 'noon', 'midnight']
    has_time = any(keyword in text.lower() for keyword in time_keywords)

    if has_time and (dt.hour != 0 or dt.minute != 0 or dt.second != 0):
        due_time = dt.strftime("%H:%M:%S")
    else:
        due_time = None

    return due_date, due_time
```

---

## Data Migrations

### Initial Schema (v1.0)
```sql
-- Create tasks table
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    due_date TEXT,
    due_time TEXT,
    priority TEXT DEFAULT 'medium' CHECK(priority IN ('low', 'medium', 'high')),
    status TEXT DEFAULT 'incomplete' CHECK(status IN ('incomplete', 'complete')),
    metadata TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);
CREATE INDEX idx_tasks_priority ON tasks(priority);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);

-- Create trigger for updated_at
CREATE TRIGGER update_tasks_timestamp
AFTER UPDATE ON tasks
BEGIN
    UPDATE tasks SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;
```

### Future Migrations (Placeholders)
```sql
-- v1.1: Add tags table (if metadata.tags grows large)
-- CREATE TABLE tags (
--     id INTEGER PRIMARY KEY AUTOINCREMENT,
--     name TEXT NOT NULL UNIQUE
-- );
--
-- CREATE TABLE task_tags (
--     task_id INTEGER,
--     tag_id INTEGER,
--     FOREIGN KEY (task_id) REFERENCES tasks(id),
--     FOREIGN KEY (tag_id) REFERENCES tags(id),
--     PRIMARY KEY (task_id, tag_id)
-- );

-- v1.2: Add recurring tasks (if needed)
-- ALTER TABLE tasks ADD COLUMN recurrence_rule TEXT;

-- v1.3: Add subtasks (if needed)
-- ALTER TABLE tasks ADD COLUMN parent_task_id INTEGER;
-- ALTER TABLE tasks ADD FOREIGN KEY (parent_task_id) REFERENCES tasks(id);
```

---

## Storage Implementation

### TodoStorage Class
```python
import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict, Any

class TodoStorage:
    """SQLite storage layer for todo tasks."""

    def __init__(self, db_path: str = "todos.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        self.create_tables()

    def create_tables(self):
        """Initialize database schema."""
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                due_time TEXT,
                priority TEXT DEFAULT 'medium' CHECK(priority IN ('low', 'medium', 'high')),
                status TEXT DEFAULT 'incomplete' CHECK(status IN ('incomplete', 'complete')),
                metadata TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
            CREATE INDEX IF NOT EXISTS idx_tasks_due_date ON tasks(due_date);
            CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority);
            CREATE INDEX IF NOT EXISTS idx_tasks_created_at ON tasks(created_at);

            CREATE TRIGGER IF NOT EXISTS update_tasks_timestamp
            AFTER UPDATE ON tasks
            BEGIN
                UPDATE tasks SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
            END;
        """)
        self.conn.commit()

    def add_task(
        self,
        title: str,
        description: Optional[str] = None,
        due_date: Optional[str] = None,
        due_time: Optional[str] = None,
        priority: str = "medium",
        metadata: Optional[Dict[str, Any]] = None
    ) -> int:
        """Add a new task and return its ID."""
        cursor = self.conn.execute(
            """
            INSERT INTO tasks (title, description, due_date, due_time, priority, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (title, description, due_date, due_time, priority, json.dumps(metadata or {}))
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_task(self, task_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve a single task by ID."""
        cursor = self.conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        if row:
            task = dict(row)
            task['metadata'] = json.loads(task.get('metadata') or '{}')
            return task
        return None

    def list_tasks(
        self,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        search_text: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """List tasks with optional filters."""
        query = "SELECT * FROM tasks WHERE 1=1"
        params = []

        if status and status != "all":
            query += " AND status = ?"
            params.append(status)

        if priority:
            query += " AND priority = ?"
            params.append(priority)

        if search_text:
            query += " AND (title LIKE ? OR description LIKE ?)"
            search_pattern = f"%{search_text}%"
            params.extend([search_pattern, search_pattern])

        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        cursor = self.conn.execute(query, params)
        tasks = []
        for row in cursor.fetchall():
            task = dict(row)
            task['metadata'] = json.loads(task.get('metadata') or '{}')
            tasks.append(task)
        return tasks

    def update_task(self, task_id: int, updates: Dict[str, Any]) -> bool:
        """Update task fields. Returns True if successful."""
        if not updates:
            return False

        set_clauses = []
        params = []

        for key, value in updates.items():
            if key in ['title', 'description', 'due_date', 'due_time', 'priority', 'status']:
                set_clauses.append(f"{key} = ?")
                params.append(value)
            elif key == 'metadata':
                set_clauses.append("metadata = ?")
                params.append(json.dumps(value))

        if not set_clauses:
            return False

        params.append(task_id)
        query = f"UPDATE tasks SET {', '.join(set_clauses)} WHERE id = ?"

        cursor = self.conn.execute(query, params)
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_task(self, task_id: int) -> bool:
        """Delete a task. Returns True if successful."""
        cursor = self.conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def close(self):
        """Close database connection."""
        self.conn.close()
```

---

## Summary

This data model provides:
- ✅ **Simple schema**: Single `tasks` table with extensible metadata
- ✅ **MCP compliance**: JSON schemas for all tool interfaces
- ✅ **Date/time flexibility**: Separate date and time fields with natural language parsing
- ✅ **Type safety**: SQLite constraints and Python type hints
- ✅ **Extensibility**: Metadata JSON field for future features
- ✅ **Performance**: Indexes on common query fields
- ✅ **Bilingual support**: UTF-8 text fields support Urdu and English

**Next**: Implement MCP server with these tool definitions and storage layer.
