import sqlite3
import json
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
        db.execute("""
            CREATE TABLE IF NOT EXISTS chat_summaries (
                chat_id TEXT PRIMARY KEY,
                summary TEXT NOT NULL,
                summarized_count INTEGER NOT NULL DEFAULT 0
            )
        """)
        columns = db.execute(
            "PRAGMA table_info(turns)"
        ).fetchall()

        column_names = [
            column[1] for column in columns
        ]

        if "sources" not in column_names:

            db.execute("""
                ALTER TABLE turns
                ADD COLUMN sources TEXT
                NOT NULL DEFAULT '[]'
            """)
def save_turn(
    chat_id,
    question,
    answer,
    sources=None
):

    with closing(sqlite3.connect(DB)) as db, db:

        db.execute("""
            INSERT INTO turns(
                chat_id,
                question,
                answer,
                sources
            )
            VALUES (?, ?, ?, ?)
        """, (
            chat_id,
            question,
            answer,
            json.dumps(
                sources or [],
                ensure_ascii=False
            )
        ))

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
            SELECT question, answer, sources
            FROM turns
            WHERE chat_id = ?
            ORDER BY id
        """, (chat_id,))

        for question, answer, sources in rows:

            messages.append({
                "role": "user",
                "content": question
            })

            messages.append({
                "role": "assistant",
                "content": answer,
                "sources": json.loads(sources or "[]")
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
        db.execute(
            "DELETE FROM chat_summaries WHERE chat_id = ?",
            (chat_id,)
        )


def rename_chat(chat_id, title):

    with closing(sqlite3.connect(DB)) as db, db:

        db.execute("""
            INSERT OR REPLACE INTO chat_titles
            (chat_id, title) VALUES (?, ?)
        """, (chat_id, title))

def save_summary(chat_id, summary, summarized_count):

    with closing(sqlite3.connect(DB)) as db, db:

        db.execute("""
            INSERT OR REPLACE INTO chat_summaries (
                chat_id,
                summary,
                summarized_count
            )
            VALUES (?, ?, ?)
        """, (
            chat_id,
            summary,
            summarized_count
        ))


def load_summary(chat_id):

    with closing(sqlite3.connect(DB)) as db:

        row = db.execute("""
            SELECT summary, summarized_count
            FROM chat_summaries
            WHERE chat_id = ?
        """, (chat_id,)).fetchone()

        if row:

            return row[0], row[1]

        return "", 0
def checkpoint_turn(chat_id, question, answer, sources, turn_id=None):
    """Persist a growing answer in one row. Never overwrite another turn."""
    data = json.dumps(sources, ensure_ascii=False)
    with closing(sqlite3.connect(DB)) as db, db:
        if turn_id is None:
            return db.execute(
                "INSERT INTO turns(chat_id, question, answer, sources) VALUES(?,?,?,?)",
                (chat_id, question, answer, data)
            ).lastrowid
        result = db.execute(
            "UPDATE turns SET answer=?, sources=? WHERE id=? AND chat_id=? AND question=?",
            (answer, data, turn_id, chat_id, question)
        )
        if result.rowcount != 1:
            raise RuntimeError("Lesson no longer belongs to this chat")
        return turn_id
