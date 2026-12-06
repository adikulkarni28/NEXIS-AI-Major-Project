
import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "users.db"


def get_connection():
    """Create a connection to the user database."""
    return sqlite3.connect(DB_PATH)


def create_users_table():
    """Create the users table if it does not exist."""

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def register_user(username, email, password_hash):
    """Register a new user."""

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO users (username, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (username, email.lower().strip(), password_hash)
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def get_user_by_email(email):
    """Retrieve a user using their email address."""

    connection = get_connection()

    user = connection.execute(
        """
        SELECT id, username, email, password_hash
        FROM users
        WHERE email = ?
        """,
        (email.lower().strip(),)
    ).fetchone()

    connection.close()

    return user
