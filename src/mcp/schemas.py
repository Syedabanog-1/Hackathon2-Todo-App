"""
Pydantic schemas for MCP tool inputs and outputs.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Any, List


class AddTaskInput(BaseModel):
    """Input schema for add_task MCP tool."""
    title: str = Field(..., min_length=1, max_length=200, description="Task title (required)")
    description: Optional[str] = Field(None, max_length=1000, description="Optional task description")
    datetime: Optional[str] = Field(
        None,
        description="Due date/time in natural language (e.g., 'tomorrow at 5pm', 'next Monday') or ISO 8601 format"
    )
    priority: str = Field("medium", description="Task priority: low, medium, or high")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional task metadata (tags, notes, etc.)")

    @field_validator('priority')
    @classmethod
    def validate_priority(cls, v: str) -> str:
        if v.lower() not in ['low', 'medium', 'high']:
            raise ValueError("Priority must be 'low', 'medium', or 'high'")
        return v.lower()


class TaskOutput(BaseModel):
    """Output schema for task operations."""
    task_id: int = Field(..., description="ID of the task")
    status: str = Field(..., description="Operation status: created, updated, deleted, error, etc.")
    message: str = Field(..., description="Human-readable confirmation or error message")
    updated_fields: Optional[List[str]] = Field(None, description="List of fields that were updated (for update operations)")


class UpdateTaskInput(BaseModel):
    """Input schema for update_task MCP tool."""
    task_id: int = Field(..., description="ID of task to update (required)")
    updates: Dict[str, Any] = Field(..., description="Fields to update")

    @field_validator('updates')
    @classmethod
    def validate_updates(cls, v: Dict[str, Any]) -> Dict[str, Any]:
        # Validate priority if present
        if 'priority' in v and v['priority'].lower() not in ['low', 'medium', 'high']:
            raise ValueError("Priority must be 'low', 'medium', or 'high'")

        # Validate status if present
        if 'status' in v and v['status'].lower() not in ['incomplete', 'complete']:
            raise ValueError("Status must be 'incomplete' or 'complete'")

        return v


class DeleteTaskInput(BaseModel):
    """Input schema for delete_task MCP tool."""
    task_id: int = Field(..., description="ID of task to delete (required)")
    confirm: bool = Field(False, description="Confirmation required for completed tasks")


class ListTasksFilter(BaseModel):
    """Filter options for list_tasks MCP tool."""
    status: Optional[str] = Field("all", description="Filter by status: incomplete, complete, or all")
    priority: Optional[str] = Field(None, description="Filter by priority: low, medium, or high")
    due_date_from: Optional[str] = Field(None, description="Filter tasks due on or after this date (ISO 8601)")
    due_date_to: Optional[str] = Field(None, description="Filter tasks due on or before this date (ISO 8601)")
    search_text: Optional[str] = Field(None, description="Search in title/description")
    tags: Optional[List[str]] = Field(None, description="Filter by tags")
    limit: int = Field(50, ge=1, le=100, description="Maximum number of tasks to return (default: 50, max: 100)")


class ListTasksInput(BaseModel):
    """Input schema for list_tasks MCP tool."""
    filter: Optional[ListTasksFilter] = Field(None, description="Optional filters for task list")


class TaskListOutput(BaseModel):
    """Output schema for list_tasks MCP tool."""
    tasks: List[Dict[str, Any]] = Field(..., description="List of tasks matching the filters")
    total_count: int = Field(..., description="Total number of matching tasks")
    status: str = Field(..., description="Operation status: success or error")
    message: str = Field(..., description="Human-readable message")
