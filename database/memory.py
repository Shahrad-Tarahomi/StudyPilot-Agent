import sqlite3

from pathlib import Path
from contextlib import closing


DB = Path(__file__).with_name("study.db")

def init_db():

    with closing(sqlite3.connect(DB)) as db, db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS turns (
                id INTEGER PRIMARY KEY,
                chat_id TEXT NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE INDEX IF NOT EXISTS chat_order
            ON turns(chat_id, id)
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS chat_titles (
                chat_id TEXT PRIMARY KEY,
                title TEXT NOT NULL
            )
        """)

def save_turn(chat_id, question, answer):

    with closing(sqlite3.connect(DB)) as db, db:

        db.execute("""
            INSERT INTO turns(chat_id, question, answer)
            VALUES (?, ?, ?)
        """, (chat_id, question, answer))

def list_chats():

    with closing(sqlite3.connect(DB)) as db:

        return db.execute("""
            SELECT t.chat_id,
                   COALESCE(c.title, substr(t.question, 1, 40))
            FROM turns t
            LEFT JOIN chat_titles c
            ON t.chat_id = c.chat_id
            WHERE t.id IN (
                SELECT MIN(id) FROM turns GROUP BY chat_id
            )
            ORDER BY t.id DESC
        """).fetchall()


def load_chat(chat_id):

    messages = []

    with closing(sqlite3.connect(DB)) as db:

        rows = db.execute("""
            SELECT question, answer
            FROM turns
            WHERE chat_id = ?
            ORDER BY id
        """, (chat_id,))

        for question, answer in rows:

            messages.append({
                "role": "user",
                "content": question
            })

            messages.append({
                "role": "assistant",
                "content": answer
            })

    return messages

def delete_chat(chat_id):

    with closing(sqlite3.connect(DB)) as db, db:

        db.execute("""
            DELETE FROM turns
            WHERE chat_id = ?
        """, (chat_id,))

        db.execute(
            "DELETE FROM chat_titles WHERE chat_id = ?",
            (chat_id,)
        )

def rename_chat(chat_id, title):

    with closing(sqlite3.connect(DB)) as db, db:

        db.execute("""
            INSERT OR REPLACE INTO chat_titles
            (chat_id, title) VALUES (?, ?)
        """, (chat_id, title))
