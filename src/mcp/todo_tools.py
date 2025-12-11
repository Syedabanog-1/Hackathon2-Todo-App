"""
MCP-compliant todo management tools for OpenAI Agents SDK.
"""
from typing import Dict, Any, List, Optional
import json

# Note: openai-agents will be installed via requirements-chatbot.txt
# For now, we'll define the tools assuming the decorator exists
# The decorator will be imported when the package is installed

from .date_parser import parse_natural_datetime, parse_date_range_keyword
from ..models.task_model import TodoStorage



# Global storage instance
_storage: Optional[TodoStorage] = None
# Global context instance
_context: Any = None


def initialize_storage(db_path: str = None):
    """Initialize the global TodoStorage instance."""
    global _storage
    _storage = TodoStorage(db_path)


def get_storage() -> TodoStorage:
    """Get the global TodoStorage instance."""
    global _storage
    if _storage is None:
        initialize_storage()
    return _storage


def set_context(context: Any):
    """Set the global conversation context."""
    global _context
    _context = context


def get_context() -> Any:
    """Get the global conversation context."""
    return _context


from agents import function_tool

# MCP Tools
@function_tool
def add_task(
    title: str,
    description: str = None,
    datetime: str = None,
    priority: str = "medium"
) -> Dict[str, Any]:
    """
    Add a new task to the todo list.

    Args:
        title: Task title (required, max 200 chars)
        description: Optional detailed description (max 1000 chars)
        datetime: Due date/time in natural language (e.g., 'tomorrow at 5pm') or ISO 8601 format
        priority: Task priority - 'low', 'medium', or 'high' (default: 'medium')

    Returns:
        Dictionary with task_id, status ('created' or 'error'), and confirmation message
    """
    try:
        storage = get_storage()

        # Parse datetime if provided
        due_date, due_time = None, None
        if datetime:
            due_date, due_time = parse_natural_datetime(datetime)

        # Validate priority
        priority = priority.lower()
        if priority not in ['low', 'medium', 'high']:
            return {
                "task_id": -1,
                "status": "error",
                "message": f"Invalid priority '{priority}'. Must be 'low', 'medium', or 'high'."
            }

        # Add task to storage
        task_id = storage.add_task(
            title=title,
            description=description,
            due_date=due_date,
            due_time=due_time,
            priority=priority,
            metadata=None
        )

        # Record in context
        context = get_context()
        if context:
            context.record_task_creation(task_id)

        # Build confirmation message
        message = f"[ID:{task_id}] ✅ Task '{title}' created successfully"
        if due_date:
            message += f" for {due_date}"
        if due_time:
            message += f" at {due_time}"
        message += f" (Priority: {priority})"

        return {
            "task_id": task_id,
            "status": "created",
            "message": message
        }

    except ValueError as e:
        return {
            "task_id": -1,
            "status": "error",
            "message": f"Validation error: {str(e)}"
        }
    except Exception as e:
        return {
            "task_id": -1,
            "status": "error",
            "message": f"Failed to create task: {str(e)}"
        }


@function_tool
def list_tasks(
    status: str = "all",
    priority: str = None,
    search_text: str = None,
    date_filter: str = None,
    limit: int = 50
) -> Dict[str, Any]:
    """
    List tasks with optional filtering.

    Args:
        status: Filter by status - 'incomplete', 'complete', or 'all' (default: 'all')
        priority: Filter by priority - 'low', 'medium', or 'high'
        search_text: Search in title and description
        date_filter: Date keyword like 'today', 'tomorrow', 'this week', or ISO 8601 date range
        limit: Maximum number of tasks to return (default: 50, max: 100)

    Returns:
        Dictionary with tasks list, total_count, status, and message
    """
    try:
        storage = get_storage()

        # Parse date filter if provided
        due_date_from, due_date_to = None, None
        if date_filter:
            due_date_from, due_date_to = parse_date_range_keyword(date_filter)

        # Get tasks from storage
        tasks = storage.list_tasks(
            status=status if status != "all" else None,
            priority=priority,
            search_text=search_text,
            due_date_from=due_date_from,
            due_date_to=due_date_to,
            limit=min(limit, 100)
        )

        # Convert Task objects to dictionaries
        tasks_data = [task.to_dict() for task in tasks]

        # Record in context
        context = get_context()
        if context:
            # Extract IDs for context recording
            task_ids = [t['id'] for t in tasks_data]
            context.record_task_list(task_ids)

        # Handle empty list
        if not tasks_data:
            message = "📋 You have no tasks"
            if status != "all":
                message += f" with status '{status}'"
            if priority:
                message += f" and priority '{priority}'"
            message += "!"
        else:
            message = _format_task_list(tasks_data, status, priority, search_text)

        return {
            "tasks": tasks_data,
            "total_count": len(tasks_data),
            "status": "success",
            "message": message
        }

    except Exception as e:
        return {
            "tasks": [],
            "total_count": 0,
            "status": "error",
            "message": f"Failed to list tasks: {str(e)}"
        }


@function_tool
def update_task(
    task_id: int,
    title: str = None,
    description: str = None,
    datetime: str = None,
    priority: str = None,
    status: str = None
) -> Dict[str, Any]:
    """
    Update an existing task.

    Args:
        task_id: ID of the task to update (required)
        title: New title
        description: New description
        datetime: New due date/time in natural language or ISO 8601 format
        priority: New priority - 'low', 'medium', or 'high'
        status: New status - 'incomplete' or 'complete'
        metadata: New metadata

    Returns:
        Dictionary with task_id, status ('updated', 'not_found', or 'error'), message, and updated_fields list
    """
    try:
        storage = get_storage()

        # Check if task exists
        task = storage.get_task(task_id)
        if not task:
            return {
                "task_id": task_id,
                "status": "not_found",
                "message": f"❌ Task with ID {task_id} not found",
                "updated_fields": []
            }

        # Build updates dictionary
        updates = {}
        updated_fields = []

        if title is not None:
            updates['title'] = title
            updated_fields.append('title')

        if description is not None:
            updates['description'] = description
            updated_fields.append('description')

        if datetime is not None:
            due_date, due_time = parse_natural_datetime(datetime)
            if due_date:
                updates['due_date'] = due_date
                updated_fields.append('due_date')
            if due_time:
                updates['due_time'] = due_time
                updated_fields.append('due_time')

        if priority is not None:
            priority = priority.lower()
            if priority not in ['low', 'medium', 'high']:
                return {
                    "task_id": task_id,
                    "status": "error",
                    "message": f"Invalid priority '{priority}'. Must be 'low', 'medium', or 'high'.",
                    "updated_fields": []
                }
            updates['priority'] = priority
            updated_fields.append('priority')

        if status is not None:
            status = status.lower()
            if status not in ['incomplete', 'complete']:
                return {
                    "task_id": task_id,
                    "status": "error",
                    "message": f"Invalid status '{status}'. Must be 'incomplete' or 'complete'.",
                    "updated_fields": []
                }
            updates['status'] = status
            updated_fields.append('status')

        # Metadata update removed to support strict schema
        # if metadata is not None:
        #     updates['metadata'] = metadata
        #     updated_fields.append('metadata')

        # Perform update
        if not updates:
            return {
                "task_id": task_id,
                "status": "error",
                "message": "No fields to update",
                "updated_fields": []
            }

        success = storage.update_task(task_id, updates)

        if success:
            # Record in context
            context = get_context()
            if context:
                context.record_task_update(task_id, updated_fields)

            message = f"✅ Task '{task.title}' updated successfully"
            if updated_fields:
                message += f" (Updated: {', '.join(updated_fields)})"

            return {
                "task_id": task_id,
                "status": "updated",
                "message": message,
                "updated_fields": updated_fields
            }
        else:
            return {
                "task_id": task_id,
                "status": "error",
                "message": "Failed to update task",
                "updated_fields": []
            }

    except ValueError as e:
        return {
            "task_id": task_id,
            "status": "error",
            "message": f"Validation error: {str(e)}",
            "updated_fields": []
        }
    except Exception as e:
        return {
            "task_id": task_id,
            "status": "error",
            "message": f"Failed to update task: {str(e)}",
            "updated_fields": []
        }


@function_tool
def delete_task(
    task_id: int,
    confirm: bool = False
) -> Dict[str, Any]:
    """
    Delete a task from the todo list.

    Args:
        task_id: ID of the task to delete (required)
        confirm: Confirmation required for completed tasks (default: False)

    Returns:
        Dictionary with task_id, status ('deleted', 'not_found', 'confirmation_required', or 'error'), and message
    """
    try:
        storage = get_storage()

        # Check if task exists
        task = storage.get_task(task_id)
        if not task:
            return {
                "task_id": task_id,
                "status": "not_found",
                "message": f"❌ Task with ID {task_id} not found"
            }

        # Check if confirmation is needed for completed tasks
        if task.status == "complete" and not confirm:
            return {
                "task_id": task_id,
                "status": "confirmation_required",
                "message": f"⚠️ Task '{task.title}' is complete. Delete anyway? Set confirm=True to proceed."
            }

        # Delete task
        success = storage.delete_task(task_id)

        if success:
            # Record in context
            context = get_context()
            if context:
                context.record_task_deletion(task_id)

            return {
                "task_id": task_id,
                "status": "deleted",
                "message": f"✅ Task '{task.title}' deleted successfully"
            }
        else:
            return {
                "task_id": task_id,
                "status": "error",
                "message": "Failed to delete task"
            }

    except Exception as e:
        return {
            "task_id": task_id,
            "status": "error",
            "message": f"Failed to delete task: {str(e)}"
        }


def _format_task_list(tasks: List[Dict[str, Any]], status: str, priority: str, search_text: str) -> str:
    """
    Format task list as markdown for display.

    Args:
        tasks: List of task dictionaries
        status: Status filter applied
        priority: Priority filter applied
        search_text: Search text applied

    Returns:
        Formatted markdown string
    """
    lines = []

    # Build filter description
    filters = []
    if status != "all":
        filters.append(f"status: {status}")
    if priority:
        filters.append(f"priority: {priority}")
    if search_text:
        filters.append(f"search: '{search_text}'")

    if filters:
        lines.append(f"📋 Tasks ({', '.join(filters)}):\n")
    else:
        lines.append(f"📋 All Tasks ({len(tasks)} total):\n")

    # Format each task
    for task in tasks:
        checkbox = "[x]" if task['status'] == 'complete' else "[ ]"
        priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(task['priority'], "⚪")

        # Include ID for frontend parsing
        line = f"[ID:{task['id']}] {checkbox} {priority_emoji} **{task['title']}**"

        if task.get('due_date'):
            line += f" (Due: {task['due_date']}"
            if task.get('due_time'):
                line += f" {task['due_time']}"
            line += ")"

        if task.get('description'):
            line += f"\n   _{task['description']}_"

        lines.append(line)

    return "\n".join(lines)


# Export all tools
__all__ = ['add_task', 'list_tasks', 'update_task', 'delete_task', 'initialize_storage', 'get_storage']
