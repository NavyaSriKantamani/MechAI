
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone


# =========================================
# DATABASE CONFIGURATION
# =========================================

DATABASE_PATH = Path(__file__).parent / "mechai.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# =========================================
# INITIALIZE DATABASE
# =========================================

def init_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                messages TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)


# =========================================
# CREATE CONVERSATION
# =========================================

def create_conversation(messages):
    now = datetime.now(timezone.utc).isoformat()

    first_message = next(
        (
            message["content"].strip()
            for message in messages
            if message["role"] == "user"
        ),
        "New Conversation"
    )

    title = first_message[:50]

    if len(first_message) > 50:
        title += "..."

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO conversations
            (title, messages, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                title,
                json.dumps(messages),
                now,
                now
            )
        )

        return cursor.lastrowid


# =========================================
# UPDATE CONVERSATION
# =========================================

def update_conversation(conversation_id, messages):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE conversations
            SET messages = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                json.dumps(messages),
                now,
                conversation_id
            )
        )

        return cursor.rowcount > 0


# =========================================
# GET ALL CONVERSATIONS
# =========================================

def get_all_conversations():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, title, created_at, updated_at
            FROM conversations
            ORDER BY updated_at DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


# =========================================
# GET ONE CONVERSATION
# =========================================

def get_conversation(conversation_id):
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        ).fetchone()

        if row is None:
            return None

        conversation = dict(row)
        conversation["messages"] = json.loads(
            conversation["messages"]
        )

        return conversation


# =========================================
# DELETE CONVERSATION
# =========================================

def delete_conversation(conversation_id):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            DELETE FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        )

        return cursor.rowcount > 0
