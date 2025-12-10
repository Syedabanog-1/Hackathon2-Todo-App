"""
Task data models and storage layer for AI Chatbot Todo Manager.
"""
import sqlite3
import json
from dataclasses import dataclass, asdict
from typing import Optional, List, Dict, Any
from datetime import datetime

from .database import get_database_path


@dataclass
class Task:
    """Task entity representing a todo item."""
    id: int
    title: str
    description: Optional[str] = None
    due_date: Optional[str] = None  # ISO 8601 date (YYYY-MM-DD)
    due_time: Optional[str] = None  # ISO 8601 time (HH:MM:SS)
    priority: str = "medium"  # "low" | "medium" | "high"
    status: str = "incomplete"  # "incomplete" | "complete"
    metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary."""
        return asdict(self)


class TodoStorage:
    """SQLite storage layer for todo tasks."""

    def __init__(self, db_path: str = None):
        """
        Initialize storage with database connection.

        Args:
            db_path: Path to SQLite database file. Uses DATABASE_PATH env var if not specified.
        """
        self.db_path = db_path or get_database_path()
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries

        # Import and initialize schema
        from .database import create_tables
        create_tables(self.db_path)

    def add_task(
        self,
        title: str,
        description: Optional[str] = None,
        due_date: Optional[str] = None,
        due_time: Optional[str] = None,
        priority: str = "medium",
        metadata: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Add a new task and return its ID.

        Args:
            title: Task title (required, max 200 chars)
            description: Optional detailed description (max 1000 chars)
            due_date: ISO 8601 date (YYYY-MM-DD)
            due_time: ISO 8601 time (HH:MM:SS)
            priority: "low" | "medium" | "high" (default: "medium")
            metadata: Additional task metadata (tags, notes, etc.)

        Returns:
            ID of the newly created task

        Raises:
            ValueError: If title is empty or exceeds max length
            sqlite3.IntegrityError: If constraint validation fails
        """
        # Validate title
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty")
        if len(title) > 200:
            raise ValueError("Task title cannot exceed 200 characters")

        # Validate description length
        if description and len(description) > 1000:
            raise ValueError("Task description cannot exceed 1000 characters")

        # Validate priority
        if priority not in ['low', 'medium', 'high']:
            raise ValueError(f"Invalid priority: {priority}. Must be 'low', 'medium', or 'high'")

        cursor = self.conn.execute(
            """
            INSERT INTO tasks (title, description, due_date, due_time, priority, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (title, description, due_date, due_time, priority, json.dumps(metadata or {}))
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_task(self, task_id: int) -> Optional[Task]:
        """
        Retrieve a single task by ID.

        Args:
            task_id: ID of the task to retrieve

        Returns:
            Task object if found, None otherwise
        """
        cursor = self.conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        if row:
            task_dict = dict(row)
            task_dict['metadata'] = json.loads(task_dict.get('metadata') or '{}')
            return Task(**task_dict)
        return None

    def list_tasks(
        self,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        search_text: Optional[str] = None,
        due_date_from: Optional[str] = None,
        due_date_to: Optional[str] = None,
        limit: int = 50
    ) -> List[Task]:
        """
        List tasks with optional filters.

        Args:
            status: Filter by status ("incomplete", "complete", or "all")
            priority: Filter by priority ("low", "medium", "high")
            search_text: Search in title and description
            due_date_from: Filter tasks due on or after this date (ISO 8601)
            due_date_to: Filter tasks due on or before this date (ISO 8601)
            limit: Maximum number of tasks to return (default: 50, max: 100)

        Returns:
            List of Task objects matching the filters
        """
        query = "SELECT * FROM tasks WHERE 1=1"
        params = []

        # Status filter
        if status and status != "all":
            query += " AND status = ?"
            params.append(status)

        # Priority filter
        if priority:
            query += " AND priority = ?"
            params.append(priority)

        # Search filter
        if search_text:
            query += " AND (title LIKE ? OR description LIKE ?)"
            search_pattern = f"%{search_text}%"
            params.extend([search_pattern, search_pattern])

        # Date range filters
        if due_date_from:
            query += " AND due_date >= ?"
            params.append(due_date_from)

        if due_date_to:
            query += " AND due_date <= ?"
            params.append(due_date_to)

        # Apply limit (max 100)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(min(limit, 100))

        cursor = self.conn.execute(query, params)
        tasks = []
        for row in cursor.fetchall():
            task_dict = dict(row)
            task_dict['metadata'] = json.loads(task_dict.get('metadata') or '{}')
            tasks.append(Task(**task_dict))
        return tasks

    def update_task(self, task_id: int, updates: Dict[str, Any]) -> bool:
        """
        Update task fields. Returns True if successful.

        Args:
            task_id: ID of the task to update
            updates: Dictionary of fields to update

        Returns:
            True if task was updated, False if task not found or no valid updates

        Raises:
            ValueError: If updates contain invalid field values
        """
        if not updates:
            return False

        # Validate updates
        if 'title' in updates and (not updates['title'] or len(updates['title']) > 200):
            raise ValueError("Invalid title: must be non-empty and max 200 characters")

        if 'description' in updates and updates['description'] and len(updates['description']) > 1000:
            raise ValueError("Description cannot exceed 1000 characters")

        if 'priority' in updates and updates['priority'] not in ['low', 'medium', 'high']:
            raise ValueError(f"Invalid priority: {updates['priority']}")

        if 'status' in updates and updates['status'] not in ['incomplete', 'complete']:
            raise ValueError(f"Invalid status: {updates['status']}")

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
        """
        Delete a task. Returns True if successful.

        Args:
            task_id: ID of the task to delete

        Returns:
            True if task was deleted, False if task not found
        """
        cursor = self.conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def close(self):
        """Close database connection."""
        self.conn.close()
