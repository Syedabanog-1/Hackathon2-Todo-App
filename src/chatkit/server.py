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
    GET endpoint for /chatkit - displays HTML interface for browser testing.
    """
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Chatbot Todo Manager</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 800px;
                margin: 50px auto;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container {
                background: white;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            }
            h1 {
                color: #667eea;
                text-align: center;
                margin-bottom: 10px;
            }
            .subtitle {
                text-align: center;
                color: #666;
                margin-bottom: 30px;
            }
            .api-info {
                background: #f8f9fa;
                padding: 20px;
                border-radius: 10px;
                border-left: 4px solid #667eea;
                margin-bottom: 20px;
            }
            .api-info h3 {
                margin-top: 0;
                color: #667eea;
            }
            .endpoint {
                background: #e9ecef;
                padding: 10px;
                border-radius: 5px;
                font-family: monospace;
                margin: 10px 0;
            }
            .method {
                display: inline-block;
                padding: 3px 8px;
                border-radius: 3px;
                font-weight: bold;
                margin-right: 10px;
            }
            .post {
                background: #28a745;
                color: white;
            }
            .get {
                background: #007bff;
                color: white;
            }
            code {
                background: #f1f3f5;
                padding: 2px 6px;
                border-radius: 3px;
                font-size: 14px;
            }
            .example {
                background: #fff3cd;
                border-left: 4px solid #ffc107;
                padding: 15px;
                margin: 15px 0;
                border-radius: 5px;
            }
            .example h4 {
                margin-top: 0;
                color: #856404;
            }
            ul {
                line-height: 1.8;
            }
            a {
                color: #667eea;
                text-decoration: none;
            }
            a:hover {
                text-decoration: underline;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🤖 AI Chatbot Todo Manager</h1>
            <p class="subtitle">Natural Language Interface for Task Management</p>
            
            <div class="api-info">
                <h3>📡 API Endpoints</h3>
                
                <div class="endpoint">
                    <span class="method post">POST</span>
                    <strong>/chatkit</strong> - Process chat messages
                </div>
                
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <strong>/health</strong> - <a href="/health">Health check</a>
                </div>
                
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <strong>/docs</strong> - <a href="/docs">Interactive API documentation</a>
                </div>
                
                <div class="endpoint">
                    <span class="method post">POST</span>
                    <strong>/reset</strong> - Reset conversation context
                </div>
                
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <strong>/context</strong> - <a href="/context">Get current context</a>
                </div>
            </div>
            
            <div class="example">
                <h4>💡 How to Use the API</h4>
                <p>Send a POST request to <code>/chatkit</code> with JSON body:</p>
                <pre><code>{
  "message": "Add a task to buy groceries tomorrow",
  "stream": false
}</code></pre>
                
                <p><strong>Example with curl:</strong></p>
                <pre><code>curl -X POST http://localhost:8000/chatkit \\
  -H "Content-Type: application/json" \\
  -d '{"message": "What's on my todo list?"}'</code></pre>
            </div>
            
            <div class="example">
                <h4>✨ Natural Language Examples</h4>
                <ul>
                    <li>"Add a task to prepare presentation for Monday"</li>
                    <li>"What do I have tomorrow?"</li>
                    <li>"Show me my high priority tasks"</li>
                    <li>"Mark the meeting task as done"</li>
                    <li>"Delete the grocery task"</li>
                </ul>
            </div>
            
            <div class="api-info">
                <h3>📚 Documentation</h3>
                <p>Visit <a href="/docs">/docs</a> for interactive API documentation with request/response examples.</p>
            </div>
        </div>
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
        response = agent.process_message(message)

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
