
import sys
import os
from pathlib import Path
from unittest.mock import MagicMock

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Mock agents module
mock_agents = MagicMock()
def pass_through_decorator(func):
    return func
mock_agents.function_tool = pass_through_decorator
mock_agents.Agent = MagicMock()
mock_agents.Runner = MagicMock()
sys.modules['agents'] = mock_agents

from src.mcp import todo_tools
from src.agent.todo_agent import TodoAgent

def verify_context_logic():
    print("="*60)
    print("VERIFYING CONTEXT LOGIC")
    print("="*60)

    # Use a temporary test database
    db_path = "./data/test_context.db"
    if os.path.exists(db_path):
        os.remove(db_path)
        
    # Initialize Agent (which initializes tools and context)
    # We mock API key since we won't call OpenAI
    agent = TodoAgent(db_path=db_path, api_key="test-key")
    
    print("[INFO] Agent initialized")
    
    # 1. Test Creation Context
    print("\n[TEST 1] Task Creation Context")
    # Simulate agent calling the tool
    result = todo_tools.add_task(title="Context Test Task")
    task_id = result['task_id']
    
    print(f"Created Task ID: {task_id}")
    print(f"Context Last Created: {agent.context.last_created_task_id}")
    print(f"Context Last Action: {agent.context.last_action}")
    
    if (agent.context.last_created_task_id == task_id and 
        agent.context.last_action == "create"):
        print("✅ Creation context recorded correctly")
    else:
        print("❌ Creation context failed")
        return

    # 2. Test List Context
    print("\n[TEST 2] Task List Context")
    todo_tools.list_tasks()
    
    print(f"Context Last Listed: {agent.context.last_listed_tasks}")
    print(f"Context Last Action: {agent.context.last_action}")
    
    if (task_id in agent.context.last_listed_tasks and 
        agent.context.last_action == "list"):
        print("✅ List context recorded correctly")
    else:
        print("❌ List context failed")
        return

    # 3. Test Context Summary Generation
    print("\n[TEST 3] Context Summary Generation")
    summary = agent._build_context_summary()
    print("Generated Summary:")
    print("-" * 20)
    print(summary)
    print("-" * 20)
    
    if (f"Last Action: list" in summary and 
        str(task_id) in summary):
        print("✅ Context summary generated correctly")
    else:
        print("❌ Context summary generation failed")
        return

    print("\n" + "="*60)
    print("ALL CONTEXT LOGIC TESTS PASSED")
    print("="*60)

    # Cleanup
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except:
            pass

if __name__ == "__main__":
    verify_context_logic()
