"""
FastAPI server for OpenAI ChatKit integration with TodoAgent.
"""
import os
import json
from typing import Dict, Any, AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
import uvicorn

# Note: openai-chatkit and openai-agents will be installed via requirements-chatbot.txt
# For now, we define the structure assuming the SDK is available
# When installed, imports will work:
# from openai_chatkit import ChatKitHandler
# from openai_agents import Runner

from ..agent.todo_agent import TodoAgent
from ..mcp import todo_tools


# Global agent instance
agent: TodoAgent = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup resources."""
    global agent

    # Startup
    print("[INFO] Initializing TodoAgent...")
    try:
        agent = TodoAgent()
        print(f"[SUCCESS] TodoAgent initialized - Session: {agent.context.session_id}")
    except Exception as e:
        print(f"[ERROR] Failed to initialize agent: {e}")
        raise

    yield

    # Shutdown
    print("[INFO] Shutting down TodoAgent...")
    if agent and hasattr(agent, 'context'):
        storage = todo_tools.get_storage()
        if storage:
            storage.close()
    print("[SUCCESS] Shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="AI Chatbot Todo Manager",
    description="Conversational interface for managing todo tasks using natural language",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware for web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "ai-chatbot-todo-manager",
        "agent_initialized": agent is not None,
        "session_id": agent.context.session_id if agent else None
    }


@app.get("/chatkit")
async def chatkit_interface():
    """
    GET endpoint for /chatkit - displays interactive Chat UI.
    """
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Chatbot Todo Manager</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            :root {
                --primary: #667eea;
                --secondary: #764ba2;
                --bg: #f4f7f6;
                --chat-bg: #ffffff;
                --user-msg: #667eea;
                --bot-msg: #f1f0f0;
            }
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 0;
                padding: 0;
                background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
                height: 100vh;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
            }
            .chat-container {
                width: 90%;
                max-width: 800px;
                background: var(--chat-bg);
                border-radius: 15px;
                box-shadow: 0 15px 30px rgba(0,0,0,0.2);
                overflow: hidden;
                display: flex;
                flex-direction: column;
                height: 80vh;
            }
            .header {
                background: var(--primary);
                color: white;
                padding: 20px;
                text-align: center;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            .header h1 {
                margin: 0;
                font-size: 1.5rem;
            }
            .status {
                font-size: 0.8rem;
                background: rgba(255,255,255,0.2);
                padding: 4px 8px;
                border-radius: 10px;
            }
            .chat-box {
                flex: 1;
                padding: 20px;
                overflow-y: auto;
                display: flex;
                flex-direction: column;
                gap: 15px;
            }
            .message {
                max-width: 80%;
                padding: 12px 16px;
                border-radius: 15px;
                line-height: 1.5;
                position: relative;
                word-wrap: break-word;
            }
            .message.user {
                align-self: flex-end;
                background: var(--user-msg);
                color: white;
                border-bottom-right-radius: 5px;
            }
            .message.bot {
                align-self: flex-start;
                background: var(--bot-msg);
                color: #333;
                border-bottom-left-radius: 5px;
            }
            .message.error {
                align-self: center;
                background: #ffebee;
                color: #c62828;
                border: 1px solid #ffcdd2;
            }
            .input-area {
                padding: 20px;
                background: #eee;
                display: flex;
                gap: 10px;
                border-top: 1px solid #ddd;
            }
            input[type="text"] {
                flex: 1;
                padding: 12px;
                border: 1px solid #ddd;
                border-radius: 25px;
                outline: none;
                font-size: 16px;
            }
            input[type="text"]:focus {
                border-color: var(--primary);
            }
            button {
                background: var(--primary);
                color: white;
                border: none;
                padding: 0 25px;
                border-radius: 25px;
                font-weight: bold;
                cursor: pointer;
                transition: transform 0.1s;
            }
            button:active {
                transform: scale(0.95);
            }
            button:disabled {
                background: #ccc;
                cursor: not-allowed;
            }
            .markdown-body pre {
                background: #2d2d2d;
                color: #ccc;
                padding: 10px;
                border-radius: 5px;
                overflow-x: auto;
            }
            .suggestions {
                padding: 10px 20px;
                display: flex;
                gap: 10px;
                overflow-x: auto;
                background: #f9f9f9;
                border-bottom: 1px solid #eee;
            }
            .suggestion-chip {
                background: white;
                border: 1px solid #ddd;
                padding: 6px 12px;
                border-radius: 15px;
                font-size: 0.9rem;
                cursor: pointer;
                white-space: nowrap;
                color: #555;
            }
            .suggestion-chip:hover {
                background: #f0f0f0;
                border-color: #ccc;
            }
            
            /* Loading dots */
            .typing {
                display: flex;
                gap: 5px;
                padding: 10px 15px;
                background: var(--bot-msg);
                border-radius: 15px;
                align-self: flex-start;
                width: fit-content;
            }
            .dot {
                width: 8px;
                height: 8px;
                background: #999;
                border-radius: 50%;
                animation: bounce 1.4s infinite ease-in-out both;
            }
            .dot:nth-child(1) { animation-delay: -0.32s; }
            .dot:nth-child(2) { animation-delay: -0.16s; }
            @keyframes bounce {
                0%, 80%, 100% { transform: scale(0); }
                40% { transform: scale(1); }
            }
        </style>
    </head>
    <body>
        <div class="chat-container">
            <div class="header">
                <div style="width: 60px"></div> <!-- Spacer -->
                <h1>🤖 TodoChat</h1>
                <div class="status" id="status">Connecting...</div>
            </div>
            
            <div class="suggestions">
                <div class="suggestion-chip" onclick="setInput('What is on my todo list?')">📋 List Tasks</div>
                <div class="suggestion-chip" onclick="setInput('Add a task to buy milk tomorrow')">➕ Add Task</div>
                <div class="suggestion-chip" onclick="setInput('What do I have tomorrow?')">📅 Tomorrow</div>
                <div class="suggestion-chip" onclick="setInput('Show high priority tasks')">🔴 High Priority</div>
            </div>

            <div class="chat-box" id="chatBox">
                <div class="message bot">
                    Hello! I'm your AI Todo Assistant. <br>
                    You can ask me to add tasks, list them, or manage your schedule using natural language.
                </div>
            </div>

            <form class="input-area" onsubmit="sendMessage(event)">
                <input type="text" id="userInput" placeholder="Type your message here..." autocomplete="off">
                <button type="submit" id="sendBtn">Send</button>
            </form>
        </div>

        <script>
            const chatBox = document.getElementById('chatBox');
            const userInput = document.getElementById('userInput');
            const sendBtn = document.getElementById('sendBtn');
            const statusDiv = document.getElementById('status');
            
            // Check health on load
            checkHealth();
            
            function setInput(text) {
                userInput.value = text;
                userInput.focus();
            }

            async function checkHealth() {
                try {
                    const res = await fetch('/health');
                    const data = await res.json();
                    if (data.status === 'healthy') {
                        statusDiv.textContent = '🟢 Online';
                        statusDiv.style.background = 'rgba(0, 128, 0, 0.2)';
                    } else {
                        statusDiv.textContent = '🔴 Issue';
                        statusDiv.style.background = 'rgba(255, 0, 0, 0.2)';
                    }
                } catch (e) {
                    statusDiv.textContent = '🔴 Offline';
                    statusDiv.style.background = 'rgba(255, 0, 0, 0.2)';
                }
            }

            function addMessage(text, sender) {
                const div = document.createElement('div');
                div.className = `message ${sender}`;
                
                // Parse IDs and add buttons if bot message
                if (sender === 'bot') {
                    // Normalize text to be safe for regex - use string replace instead of regex literal for safety in Python string
                    let htmlText = text.split('\\n').join('<br>');
                    
                    // Regex to find [ID:123] pattern - use constructor to avoid literal backslash issues
                    // Pattern: \[ID\s*:\s*(\d+)\]
                    // Quadruple escape for Python string -> JS string -> Regex: \\\\[ID\\\\s*:\\\\s*(\\\\d+)\\\\]
                    const idRegex = new RegExp("\\\\[ID\\\\s*:\\\\s*(\\\\d+)\\\\]", "g");
                    
                    if (idRegex.test(htmlText)) {
                         htmlText = htmlText.replace(idRegex, (match, id) => {
                            // Ensure ID is passed as a number or string safely
                            return `<span class="task-actions" style="display: inline-block; margin-left: 10px; white-space: nowrap;">
                                <button type="button" onclick="updateTask('${id}')" title="Update" style="padding: 4px 8px; font-size: 0.9rem; background: #e0e0e0; border: 1px solid #ccc; border-radius: 4px; color: #333; margin-right: 5px; cursor: pointer; display: inline-flex; align-items: center;">✏️ Edit</button>
                                <button type="button" onclick="deleteTask('${id}')" title="Delete" style="padding: 4px 8px; font-size: 0.9rem; background: #ffebee; border: 1px solid #ffcdd2; border-radius: 4px; color: #c62828; cursor: pointer; display: inline-flex; align-items: center;">🗑️ Del</button>
                            </span>`;
                        });
                        // Use inline-block and specific styling to ensure visibility
                        div.innerHTML = htmlText;
                    } else {
                         div.textContent = text;
                         div.style.whiteSpace = 'pre-wrap';
                    }
                } else {
                    div.textContent = text;
                     div.style.whiteSpace = 'pre-wrap';
                }

                chatBox.appendChild(div);
                chatBox.scrollTop = chatBox.scrollHeight;
            }

            function updateTask(id) {
                const input = document.getElementById('userInput');
                input.value = `Update task ${id} to `;
                input.focus();
            }

            function deleteTask(id) {
                 if(confirm('Are you sure you want to delete this task?')) {
                    setInput(`Delete task ${id}`);
                    document.getElementById('sendBtn').click();
                 }
            }

            function showTyping() {
                const div = document.createElement('div');
                div.className = 'typing';
                div.id = 'typingIndicator';
                div.innerHTML = '<div class="dot"></div><div class="dot"></div><div class="dot"></div>';
                chatBox.appendChild(div);
                chatBox.scrollTop = chatBox.scrollHeight;
                return div;
            }

            function removeTyping() {
                const el = document.getElementById('typingIndicator');
                if (el) el.remove();
            }

            async function sendMessage(e) {
                e.preventDefault();
                const message = userInput.value.trim();
                if (!message) return;

                // Add user message
                addMessage(message, 'user');
                userInput.value = '';
                userInput.disabled = true;
                sendBtn.disabled = true;
                
                showTyping();

                try {
                    const response = await fetch('/chatkit', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            message: message,
                            stream: false
                        })
                    });

                    const data = await response.json();
                    removeTyping();
                    userInput.disabled = false;
                    sendBtn.disabled = false;
                    userInput.focus();

                    if (response.ok) {
                        addMessage(data.response, 'bot');
                    } else {
                        addMessage(`Error: ${data.detail || 'Something went wrong'}`, 'error');
                    }
                } catch (error) {
                    removeTyping();
                    userInput.disabled = false;
                    sendBtn.disabled = false;
                    addMessage(`Network Error: ${error.message}`, 'error');
                }
            }
        </script>
    </body>
    </html>
    """
    from fastapi.responses import HTMLResponse
    return HTMLResponse(content=html_content)


@app.post("/chatkit")
async def chatkit_endpoint(request: Request):
    """
    ChatKit endpoint for processing chat messages.

    Accepts POST requests with JSON body:
    {
        "message": "User's natural language input",
        "stream": true/false  (optional, default: false)
    }

    Returns:
    - If stream=true: Server-Sent Events (SSE) stream
    - If stream=false: JSON response with agent's reply
    """
    if not agent:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    try:
        # Parse request body
        body = await request.json()
        message = body.get("message", "").strip()
        stream = body.get("stream", False)

        if not message:
            raise HTTPException(status_code=400, detail="Message cannot be empty")

        # Process message with agent
        # TODO: Implement actual streaming when openai-agents is installed
        # For now, return synchronous response
        response = await agent.process_message(message)

        if stream:
            # Return streaming response (SSE format)
            async def generate_stream() -> AsyncIterator[str]:
                """Generate SSE stream for real-time updates."""
                # TODO: Implement actual streaming with OpenAI Agents SDK
                # For now, send the complete response
                yield f"data: {json.dumps({'type': 'message', 'content': response})}\n\n"
                yield f"data: {json.dumps({'type': 'done'})}\n\n"

            return StreamingResponse(
                generate_stream(),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "X-Accel-Buffering": "no"
                }
            )
        else:
            # Return JSON response
            return JSONResponse({
                "response": response,
                "session_id": agent.context.session_id,
                "message_count": agent.context.message_count
            })

    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON body")
    except Exception as e:
        print(f"[ERROR] Error processing message: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")


@app.post("/reset")
async def reset_context():
    """Reset conversation context to start fresh."""
    if not agent:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    old_session = agent.context.session_id
    agent.reset_context()
    new_session = agent.context.session_id

    return {
        "status": "success",
        "message": "Conversation context reset",
        "old_session_id": old_session,
        "new_session_id": new_session
    }


@app.get("/context")
async def get_context():
    """Get current conversation context."""
    if not agent:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    return agent.context.to_dict()


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "AI Chatbot Todo Manager",
        "version": "1.0.0",
        "endpoints": {
            "health": "GET /health - Health check",
            "chatkit": "POST /chatkit - Process chat messages",
            "reset": "POST /reset - Reset conversation context",
            "context": "GET /context - Get current context",
            "docs": "GET /docs - OpenAPI documentation"
        },
        "status": "operational" if agent else "initializing"
    }


def create_app() -> FastAPI:
    """Factory function to create FastAPI app."""
    return app


if __name__ == '__main__':
    """Run server directly for testing."""
    port = int(os.getenv('CHATBOT_PORT', 8000))
    host = os.getenv('CHATBOT_HOST', 'localhost')

    print(f"Starting AI Chatbot Todo Manager on {host}:{port}")
    uvicorn.run(app, host=host, port=port, log_level="info")
