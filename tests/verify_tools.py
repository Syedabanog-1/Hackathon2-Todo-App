
import sys
import os

from pathlib import Path
from unittest.mock import MagicMock

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Mock agents module explicitly to handle the import in todo_tools
# This must be done BEFORE importing todo_tools
mock_agents = MagicMock()
def pass_through_decorator(func):
    return func
mock_agents.function_tool = pass_through_decorator
sys.modules['agents'] = mock_agents

from src.mcp import todo_tools
from src.models.task_model import TodoStorage

def verify_tools():
    print("="*60)
    print("VERIFYING TASK TOOLS")
    print("="*60)

    # Use a temporary test database
    db_path = "./data/test_verification.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    
    print(f"[INFO] Initializing storage at {db_path}")
    todo_tools.initialize_storage(db_path)
    
    # 1. Test Add Task
    print("\n[TEST 1] Add Task")
    result = todo_tools.add_task(title="Test Task", priority="medium")
    print(f"Result: {result}")
    task_id = result.get("task_id")
    
    if result["status"] == "created" and task_id > 0:
        print("✅ Add Task passed")
    else:
        print("❌ Add Task failed")
        return

    # 2. Test Update Task (Title and Priority)
    print("\n[TEST 2] Update Task")
    result = todo_tools.update_task(task_id=task_id, title="Updated Task", priority="high")
    print(f"Result: {result}")
    
    # Verify update
    storage = todo_tools.get_storage()
    task = storage.get_task(task_id)
    
    if (result["status"] == "updated" and 
        task.title == "Updated Task" and 
        task.priority == "high"):
        print("✅ Update Task passed")
    else:
        print("❌ Update Task failed")
        print(f"   Expected: Updated Task, high")
        print(f"   Actual: {task.title}, {task.priority}")
        return

    # 3. Test Delete Task
    print("\n[TEST 3] Delete Task")
    result = todo_tools.delete_task(task_id=task_id)
    print(f"Result: {result}")
    
    # Verify deletion
    task = storage.get_task(task_id)
    
    if result["status"] == "deleted" and task is None:
        print("✅ Delete Task passed")
    else:
        print("❌ Delete Task failed")
        return

    print("\n" + "="*60)
    print("ALL TESTS PASSED")
    print("="*60)
    
    # Cleanup
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except:
            pass

if __name__ == "__main__":
    verify_tools()
