"""
Conversation context management for AI Chatbot Todo Manager.
"""
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


@dataclass
class ConversationContext:
    """
    Manages conversation state and context for the todo agent.

    Tracks referenced tasks, last actions, and conversation metadata
    to enable context-aware responses and follow-up commands.
    """
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    user_id: Optional[str] = None
    started_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_activity: str = field(default_factory=lambda: datetime.now().isoformat())
    message_count: int = 0

    # Context tracking
    referenced_tasks: List[int] = field(default_factory=list)  # Task IDs mentioned recently
    last_created_task_id: Optional[int] = None  # Most recently created task
    last_listed_tasks: List[int] = field(default_factory=list)  # Task IDs from last list command
    last_action: Optional[str] = None  # Last performed action (create, update, delete, list)
    last_action_details: Dict[str, Any] = field(default_factory=dict)  # Details about last action

    # User preferences
    language: str = "en"  # "en" | "ur"
    pending_clarification: Optional[Dict[str, Any]] = None  # Ambiguous requests awaiting clarification

    def update_activity(self):
        """Update last activity timestamp and increment message count."""
        self.last_activity = datetime.now().isoformat()
        self.message_count += 1

    def record_task_creation(self, task_id: int):
        """
        Record a newly created task.

        Args:
            task_id: ID of the created task
        """
        self.last_created_task_id = task_id
        self.last_action = "create"
        self.last_action_details = {"task_id": task_id}
        self.add_referenced_task(task_id)
        self.update_activity()

    def record_task_list(self, task_ids: List[int]):
        """
        Record tasks from a list command.

        Args:
            task_ids: List of task IDs returned
        """
        self.last_listed_tasks = task_ids.copy()
        self.last_action = "list"
        self.last_action_details = {"task_ids": task_ids, "count": len(task_ids)}
        # Add all listed tasks to referenced tasks
        for task_id in task_ids:
            self.add_referenced_task(task_id)
        self.update_activity()

    def record_task_update(self, task_id: int, updated_fields: List[str]):
        """
        Record a task update.

        Args:
            task_id: ID of the updated task
            updated_fields: List of fields that were updated
        """
        self.last_action = "update"
        self.last_action_details = {"task_id": task_id, "fields": updated_fields}
        self.add_referenced_task(task_id)
        self.update_activity()

    def record_task_deletion(self, task_id: int):
        """
        Record a task deletion.

        Args:
            task_id: ID of the deleted task
        """
        self.last_action = "delete"
        self.last_action_details = {"task_id": task_id}
        # Remove from referenced tasks
        if task_id in self.referenced_tasks:
            self.referenced_tasks.remove(task_id)
        self.update_activity()

    def add_referenced_task(self, task_id: int):
        """
        Add a task to the referenced tasks list.

        Maintains a sliding window of recently mentioned tasks (max 10).

        Args:
            task_id: ID of the task to reference
        """
        # Remove if already present
        if task_id in self.referenced_tasks:
            self.referenced_tasks.remove(task_id)

        # Add to front of list
        self.referenced_tasks.insert(0, task_id)

        # Keep only last 10 referenced tasks
        if len(self.referenced_tasks) > 10:
            self.referenced_tasks = self.referenced_tasks[:10]

    def get_most_recent_task(self) -> Optional[int]:
        """
        Get the most recently referenced task ID.

        Returns:
            Task ID or None if no tasks referenced
        """
        if self.referenced_tasks:
            return self.referenced_tasks[0]
        return self.last_created_task_id

    def get_task_by_ordinal(self, ordinal: int) -> Optional[int]:
        """
        Get task ID by ordinal position from last list (1-indexed).

        Args:
            ordinal: Position in last listed tasks (1 = first, 2 = second, etc.)

        Returns:
            Task ID or None if ordinal is invalid
        """
        if 1 <= ordinal <= len(self.last_listed_tasks):
            return self.last_listed_tasks[ordinal - 1]
        return None

    def set_pending_clarification(self, clarification_type: str, details: Dict[str, Any]):
        """
        Set a pending clarification request.

        Args:
            clarification_type: Type of clarification needed (e.g., "ambiguous_task", "multiple_matches")
            details: Details about what needs clarification
        """
        self.pending_clarification = {
            "type": clarification_type,
            "details": details,
            "asked_at": datetime.now().isoformat()
        }

    def clear_pending_clarification(self):
        """Clear any pending clarification."""
        self.pending_clarification = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert context to dictionary for serialization."""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "started_at": self.started_at,
            "last_activity": self.last_activity,
            "message_count": self.message_count,
            "referenced_tasks": self.referenced_tasks,
            "last_created_task_id": self.last_created_task_id,
            "last_listed_tasks": self.last_listed_tasks,
            "last_action": self.last_action,
            "last_action_details": self.last_action_details,
            "language": self.language,
            "pending_clarification": self.pending_clarification
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ConversationContext':
        """Create ConversationContext from dictionary."""
        return cls(**data)
