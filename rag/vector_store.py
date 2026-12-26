import sqlite3
import json
import numpy as np

from pathlib import Path
from contextlib import closing

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "vectors.db"


def get_connection():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    return sqlite3.connect(DB_PATH)

def initialize_database():
    
    connection = get_connection()

    try:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS embeddings (
                id TEXT PRIMARY KEY,
                text TEXT NOT NULL,
                metadata TEXT NOT NULL,
                embedding BLOB NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS index_state (
                id INTEGER PRIMARY KEY,
                version INTEGER NOT NULL
            )
        """)

        connection.execute("""
            INSERT OR IGNORE INTO index_state
            VALUES (1, 0)
        """)
        connection.commit()

    finally:

        connection.close()

def save_embeddings(
    documents: list[dict],
    vectors: np.ndarray
):

    """Replace the complete document index."""

    if len(documents) != len(vectors):
        raise ValueError("Documents and vectors count mismatch.")

    if not documents:
        raise ValueError("No documents to save.")

    connection = get_connection()

    try:

        with connection:
            mark_changed(connection)
            connection.execute("DELETE FROM embeddings")

            for document, vector in zip(documents, vectors):

                connection.execute("""
                    INSERT INTO embeddings
                    (id, text, metadata, embedding)
                    VALUES (?, ?, ?, ?)
                """, (
                    document["id"],
                    document["text"],
                    json.dumps(
                        document["metadata"],
                        ensure_ascii=False
                    ),
                    vector.astype(np.float32).tobytes()
                ))

    finally:

        connection.close()

def load_embeddings():

    """Load documents and vectors from SQLite."""

    connection = get_connection()

    try:

        rows = connection.execute("""
            SELECT id, text, metadata, embedding
            FROM embeddings
        """).fetchall()

    finally:

        connection.close()

    documents = []
    vectors = []

    for row in rows:

        documents.append({
            "id": row[0],
            "text": row[1],
            "metadata": json.loads(row[2])
        })

        vector = np.frombuffer(
            row[3],
            dtype=np.float32
        )

        vectors.append(vector)

    return documents, np.array(vectors)
def add_embeddings(
    documents: list[dict],
    vectors: np.ndarray
):

    """Add new embeddings without rebuilding the index."""

    if len(documents) != len(vectors):
        raise ValueError("Documents and vectors count mismatch.")

    connection = get_connection()

    try:

        with connection:
            mark_changed(connection)
            if not documents:
                raise ValueError("No documents to index.")

            filename = documents[0]["metadata"]["filename"]

            if any(
                doc["metadata"]["filename"] != filename
                for doc in documents
            ):
                raise ValueError("Expected a single document.")

            connection.execute("""
                DELETE FROM embeddings
                WHERE json_extract(
                    metadata, '$.filename'
                ) = ?
            """, (filename,))

            for document, vector in zip(documents, vectors):

                connection.execute("""
                    INSERT OR REPLACE INTO embeddings
                    (id, text, metadata, embedding)
                    VALUES (?, ?, ?, ?)
                """, (
                    document["id"],
                    document["text"],
                    json.dumps(
                        document["metadata"],
                        ensure_ascii=False
                    ),
                    vector.astype(np.float32).tobytes()
                ))

    finally:

        connection.close()

def get_document_stats() -> dict:

    """Return chunk counts for indexed documents."""

    initialize_database()

    connection = get_connection()

    try:

        rows = connection.execute("""
            SELECT
                json_extract(metadata, '$.filename'),
                COUNT(*)
            FROM embeddings
            GROUP BY json_extract(metadata, '$.filename')
        """).fetchall()

        return dict(rows)

    finally:

        connection.close()

def delete_document_embeddings(filename: str) -> int:

    """Delete embeddings belonging to one document."""

    initialize_database()

    connection = get_connection()

    try:

        with connection:
            mark_changed(connection)
            cursor = connection.execute("""
                DELETE FROM embeddings
                WHERE json_extract(
                    metadata, '$.filename'
                ) = ?
            """, (filename,))

            return cursor.rowcount

    finally:

        connection.close()

def index_version() -> int:

    """Return the current database index version."""

    with closing(get_connection()) as db:

        return db.execute("""
            SELECT version
            FROM index_state
            WHERE id = 1
        """).fetchone()[0]


def mark_changed(connection):

    """Increment index version after a modification."""

    connection.execute("""
        UPDATE index_state
        SET version = version + 1
        WHERE id = 1
    """)