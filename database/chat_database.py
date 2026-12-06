
import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "chat_history.db"


def get_connection():
    """Connect to the chat history database."""

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def create_chat_table():
    """Create the chat history table."""

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_chat_user
        ON chat_history(user_id, id)
    """)

    connection.commit()
    connection.close()


def save_message(user_id, role, content):
    """Save one conversation message for a user."""

    connection = get_connection()

    connection.execute(
        """
        INSERT INTO chat_history (user_id, role, content)
        VALUES (?, ?, ?)
        """,
        (user_id, role, content)
    )

    connection.commit()
    connection.close()


def get_chat_history(user_id):
    """Retrieve conversation history for one user."""

    connection = get_connection()

    messages = connection.execute(
        """
        SELECT role, content
        FROM chat_history
        WHERE user_id = ?
        ORDER BY id ASC
        """,
        (user_id,)
    ).fetchall()

    connection.close()

    return [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in messages
    ]


def clear_chat_history(user_id):
    """Delete conversation history for one user."""

    connection = get_connection()

    connection.execute(
        """
        DELETE FROM chat_history
        WHERE user_id = ?
        """,
        (user_id,)
    )

    connection.commit()
    connection.close()
