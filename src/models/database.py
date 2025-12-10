"""
Database initialization and schema management for AI Chatbot Todo Manager.
"""
import sqlite3
import os
from pathlib import Path


def get_database_path() -> str:
    """Get database path from environment or use default."""
    db_path = os.getenv('DATABASE_PATH', './data/tasks.db')

    # Create data directory if it doesn't exist
    db_dir = Path(db_path).parent
    db_dir.mkdir(parents=True, exist_ok=True)

    return db_path


def create_tables(db_path: str = None) -> None:
    """
    Initialize database schema with tasks table, indexes, and triggers.

    Args:
        db_path: Path to SQLite database file. Uses DATABASE_PATH env var if not specified.
    """
    if db_path is None:
        db_path = get_database_path()

    conn = sqlite3.connect(db_path)

    try:
        conn.executescript("""
            -- Create tasks table
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                due_time TEXT,
                priority TEXT DEFAULT 'medium' CHECK(priority IN ('low', 'medium', 'high')),
                status TEXT DEFAULT 'incomplete' CHECK(status IN ('incomplete', 'complete')),
                metadata TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            -- Create indexes for common queries
            CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
            CREATE INDEX IF NOT EXISTS idx_tasks_due_date ON tasks(due_date);
            CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority);
            CREATE INDEX IF NOT EXISTS idx_tasks_created_at ON tasks(created_at);

            -- Create trigger for automatic updated_at timestamp
            CREATE TRIGGER IF NOT EXISTS update_tasks_timestamp
            AFTER UPDATE ON tasks
            BEGIN
                UPDATE tasks SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
            END;
        """)

        conn.commit()
        print(f"[SUCCESS] Database initialized successfully at: {db_path}")

    except Exception as e:
        print(f"[ERROR] Error initializing database: {e}")
        raise
    finally:
        conn.close()


def main():
    """CLI entry point for manual database initialization."""
    import sys

    db_path = sys.argv[1] if len(sys.argv) > 1 else None
    create_tables(db_path)

    print("\nDatabase schema created:")
    print("  - tasks table with validation constraints")
    print("  - indexes on status, due_date, priority, created_at")
    print("  - trigger for updated_at timestamp")


if __name__ == '__main__':
    main()
