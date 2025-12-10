"""
Main entry point for AI Chatbot Todo Manager.

This module starts the FastAPI server with ChatKit integration,
allowing users to manage their todo list through natural language conversation.
"""
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import uvicorn
from dotenv import load_dotenv


def validate_environment():
    """
    Validate that required environment variables are set.

    Raises:
        ValueError: If OPENAI_API_KEY is not set
    """
    if not os.getenv('OPENAI_API_KEY'):
        print("[ERROR] OPENAI_API_KEY environment variable not set")
        print("\nPlease set your OpenAI API key:")
        print("  1. Copy .env.example to .env")
        print("  2. Edit .env and add your OPENAI_API_KEY")
        print("  3. Or set it in your environment:")
        print("     export OPENAI_API_KEY='your-key-here'  (Linux/Mac)")
        print("     set OPENAI_API_KEY=your-key-here       (Windows)")
        raise ValueError("OPENAI_API_KEY not configured")


def main():
    """
    Main entry point for the chatbot server.

    Loads environment variables, validates configuration,
    and starts the FastAPI server with uvicorn.
    """
    print("=" * 60)
    print("AI Chatbot Todo Manager")
    print("=" * 60)

    # Load environment variables from .env file
    env_path = project_root / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        print(f"[INFO] Loaded environment from: {env_path}")
    else:
        print(f"[WARNING] No .env file found at: {env_path}")
        print("[INFO] Using system environment variables")

    # Validate environment
    try:
        validate_environment()
    except ValueError as e:
        sys.exit(1)

    # Get server configuration
    host = os.getenv('CHATBOT_HOST', '0.0.0.0')
    port = int(os.getenv('CHATBOT_PORT', 8000))
    log_level = os.getenv('LOG_LEVEL', 'info').lower()

    print(f"\n[INFO] Server configuration:")
    print(f"  Host: {host}")
    print(f"  Port: {port}")
    print(f"  Log Level: {log_level}")
    print(f"  Database: {os.getenv('DATABASE_PATH', './data/tasks.db')}")

    print(f"\n[INFO] Starting server...")
    print(f"[INFO] API will be available at: http://{host}:{port}")
    print(f"[INFO] API documentation: http://{host}:{port}/docs")
    print(f"[INFO] Health check: http://{host}:{port}/health")
    print("\n[INFO] Press CTRL+C to stop the server\n")
    print("=" * 60)

    # Start uvicorn server
    try:
        uvicorn.run(
            "src.chatkit.server:app",
            host=host,
            port=port,
            log_level=log_level,
            reload=False,  # Set to True for development
            access_log=True
        )
    except KeyboardInterrupt:
        print("\n\n[INFO] Server stopped by user")
    except Exception as e:
        print(f"\n[ERROR] Server error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
