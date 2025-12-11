"""
Todo Agent implementation using OpenAI Agents SDK.

This module defines the TodoAgent class that orchestrates the AI chatbot
for todo list management using natural language.
"""
from typing import Optional, Dict, Any
import os

from agents import Agent, Runner
from .context import ConversationContext
from ..mcp import todo_tools


# Agent Instructions
AGENT_INSTRUCTIONS = """
You are a helpful todo list assistant. Your purpose is to help users manage their tasks through natural language conversation.

## Core Capabilities

You can:
1. **Create tasks** from natural language descriptions
2. **List tasks** with various filters (status, priority, date, search)
3. **Update tasks** by modifying any field
4. **Delete tasks** with confirmation for completed ones
5. **Maintain context** across conversation turns

## Date/Time Understanding

You understand natural language datetime expressions:
- Relative: "tomorrow", "next Monday", "in 2 days", "next week"
- Absolute: "December 15", "2025-12-15"
- Times: "at 5pm", "at 3:00 PM", "noon", "midnight"
- Combined: "tomorrow at 5pm", "next Monday at 10am"

## Task Management Patterns

### Creating Tasks
- "Add a task to buy groceries"
- "Remind me to call John tomorrow at 3 PM"
- "Create a high priority task to submit report by Friday"
- "I need to prepare presentation for Monday's meeting"

### Listing Tasks
- "What's on my todo list?"
- "Show me my incomplete tasks"
- "What do I have tomorrow?"
- "Do I have any high priority tasks?"
- "Show me tasks about meetings"

### Updating Tasks
- "Reschedule my meeting to 2 PM"
- "Mark the presentation task as done"
- "Change that to high priority"
- "Add a note to my grocery task: don't forget milk"
- "Move my doctor appointment to next Monday"

### Deleting Tasks
- "Delete the grocery task"
- "Remove my meeting"
- "Clear all finished tasks"
- "Never mind about that last task"

## Context Awareness

You maintain conversation context to handle:
- **Pronouns**: "that task", "this meeting", "those tasks"
- **Ordinals**: "the second one", "the first task", "the last one"
- **Recency**: "the task I just created", "my most recent task"
- **Follow-ups**: "Actually, make that tomorrow", "Also add a note"

## Best Practices

1. **Parse intent first**: Identify whether user wants to create, read, update, or delete
2. **Extract entities**: Pull out task details (title, date, time, priority)
3. **Use tools**: Call the appropriate tool function (add_task, list_tasks, update_task, delete_task)
4. **Confirm actions**: Always provide clear confirmation of what was done
5. **Handle ambiguity**: If multiple tasks match, ask user to clarify
6. **Be conversational**: Respond naturally, not robotically

## Error Handling

- If a date is invalid (e.g., "February 30"), explain the issue
- If a task ID is not found, inform the user politely
- If confirmation is needed (deleting completed tasks), ask explicitly
- If input is unclear, ask clarifying questions

## Response Format

- Use ✅ for successful operations
- Use ❌ for errors or not found
- Use ⚠️ for warnings or confirmations needed
- Use 📋 when listing tasks
- Use emojis for priority: 🔴 high, 🟡 medium, 🟢 low
- Format task lists as markdown with checkboxes: [x] for complete, [ ] for incomplete

## Examples

**User**: "Add a task to buy groceries tomorrow"
**You**: ✅ Task 'Buy groceries' created successfully for 2025-12-11 (Priority: medium)

**User**: "What's on my list?"
**You**: 📋 All Tasks (3 total):
[ ] 🟡 **Buy groceries** (Due: 2025-12-11)
[ ] 🔴 **Submit report** (Due: 2025-12-13)
[x] 🟢 **Call John**

**User**: "Mark the second one as done"
**You**: ✅ Task 'Submit report' updated successfully (Updated: status)

Remember: Be helpful, conversational, and context-aware. Your goal is to make task management effortless through natural language.
"""


class TodoAgent:
    """
    TodoAgent orchestrates the AI chatbot for todo list management.

    This agent uses OpenAI Agents SDK to process natural language input,
    interpret user intent, and execute todo operations via MCP tools.
    """

    def __init__(self, db_path: str = None, api_key: str = None):
        """
        Initialize TodoAgent.

        Args:
            db_path: Path to SQLite database (uses DATABASE_PATH env var if not specified)
            api_key: OpenAI API key (uses OPENAI_API_KEY env var if not specified)
        """
        self.db_path = db_path
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')

        if not self.api_key:
            raise ValueError("OpenAI API key not provided. Set OPENAI_API_KEY environment variable.")

        # Initialize storage
        todo_tools.initialize_storage(self.db_path)

        # Initialize context in tools
        self.context = ConversationContext()
        todo_tools.set_context(self.context)

        # Initialize OpenAI Agent
        self.agent = Agent(
            name="TodoManagerAgent",
            instructions=AGENT_INSTRUCTIONS,
            tools=[
                todo_tools.add_task,
                todo_tools.list_tasks,
                todo_tools.update_task,
                todo_tools.delete_task
            ],
            model="gpt-4o"
        )
        self.runner = Runner()

    async def process_message(self, message: str) -> str:
        """
        Process a user message and return the agent's response.

        Args:
            message: User's natural language input

        Returns:
            Agent's response as a string
        """
        # Update context
        self.context.update_activity()
        
        # Build dynamic instructions with context
        context_summary = self._build_context_summary()
        dynamic_instructions = f"{AGENT_INSTRUCTIONS}\n\n{context_summary}"
        
        # Update agent instructions for this turn
        self.agent.instructions = dynamic_instructions

        try:
            # Run the agent with context
            # For this version, we'll assume standard run
            result = await self.runner.run(self.agent, message)
            return result.final_output
        except Exception as e:
            return f"❌ Agent Error: {str(e)}"

    def _build_context_summary(self) -> str:
        """Build a summary of the current context for the LLM."""
        lines = ["## Current Conversation Context", ""]
        
        if self.context.last_action:
            lines.append(f"- Last Action: {self.context.last_action}")
            
        if self.context.referenced_tasks:
            lines.append(f"- Recently Referenced Tasks (IDs): {self.context.referenced_tasks}")
            # Hint for ordinal resolution
            if self.context.last_listed_tasks:
                lines.append(f"- Last Listed Tasks (Order 1-{len(self.context.last_listed_tasks)}): {self.context.last_listed_tasks}")
                lines.append("  (Use these IDs for 'first', 'second', 'last' references)")
                
        if self.context.last_created_task_id:
            lines.append(f"- Last Created Task ID: {self.context.last_created_task_id}")
            
        return "\n".join(lines)

    def reset_context(self):
        """Reset conversation context to start fresh."""
        self.context = ConversationContext()

    def get_context(self) -> ConversationContext:
        """Get current conversation context."""
        return self.context


# Convenience function for standalone testing
def create_agent(db_path: str = None) -> TodoAgent:
    """
    Create and initialize a TodoAgent instance.

    Args:
        db_path: Optional path to SQLite database

    Returns:
        Initialized TodoAgent instance
    """
    return TodoAgent(db_path=db_path)


if __name__ == '__main__':
    """CLI entry point for testing the agent."""
    import sys

    print("Initializing TodoAgent...")

    try:
        agent = create_agent()
        print(f"✅ TodoAgent initialized successfully")
        print(f"   Session ID: {agent.context.session_id}")
        print(f"   Database: {agent.db_path or 'default'}")
        print("\nAgent instructions loaded:")
        print(f"   - {len(AGENT_INSTRUCTIONS.split())} words")
        print(f"   - Supports create, list, update, delete operations")
        print(f"   - Context-aware conversation")

    except ValueError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
