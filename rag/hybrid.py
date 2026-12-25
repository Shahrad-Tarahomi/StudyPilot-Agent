import re

from collections import Counter
from math import log1p
from functools import lru_cache

from rag.vector_store import index_version
from rag.embeddings import embed_query

from rag.vector_store import (
    initialize_database,
    load_embeddings
)
def tokens(text: str) -> list[str]:

    """Normalize and tokenize Persian and English text."""

    text = text.lower()

    text = text.replace("ي", "ی")
    text = text.replace("ك", "ک")
    text = text.replace("\u200c", " ")

    return re.findall(
        r"\w+|==|!=|>=|<=|\+\+|--|&&|\|\||[-+*/%<>=]",
        text
    )
def bm25(query, rows):

    """Calculate BM25 keyword relevance scores."""

    n = len(rows)

    lengths = [
        sum(row.values())
        for row in rows
    ]

    avg = sum(lengths) / n or 1

    scores = Counter()

    for word in sorted(set(tokens(query))):

        df = sum(
            word in row
            for row in rows
        )

        idf = log1p(
            (n - df + 0.5) / (df + 0.5)
        )

        for i, row in enumerate(rows):

            tf = row[word]

            if tf:

                norm = 1.5 * (
                    0.25 + 0.75 * lengths[i] / avg
                )

                scores[i] += (
                    idf * tf * 2.5 / (tf + norm)
                )

    return scores

def title(doc):

    """Extract a probable document heading."""

    if doc["metadata"].get("chunk_index", 0) != 0:
        return ""

    for line in doc["text"].splitlines():

        if line.strip() and not line.strip().isdigit():

            return line[:120]

    return ""
@lru_cache(maxsize=1)
def _prepare_database():

    initialize_database()


@lru_cache(maxsize=1)
def _load_index(version: int):

    """Cache vectors and tokenized documents in RAM."""

    docs, vectors = load_embeddings()

    rows = [
        Counter(tokens(doc["text"]))
        for doc in docs
    ]

    titles = [
        Counter(tokens(title(doc)))
        for doc in docs
    ]

    return docs, vectors, rows, titles
def hybrid_search(
    query: str,
    english_query: str | None = None,
    top_k: int = 5
) -> list[dict]:

    """Combine semantic, keyword and title search."""

    if not query.strip() or top_k < 1:
        raise ValueError("Invalid query or top_k")

    _prepare_database()

    docs, vectors, rows, titles = _load_index(
        index_version()
    )

    if not docs:
        return []

    queries = dict.fromkeys([
        english_query or query,
        query
    ])

    fused = Counter()

    depth = max(10, top_k)

    for q in queries:

        # Semantic Search
        dense = (
            vectors @ embed_query(q)
        ).argsort()[::-1][:depth]

        # BM25 Search
        sparse = [
            i
            for i, _ in bm25(q, rows).most_common(depth)
        ]

        # Title Search
        headings = [
            i
            for i, _ in bm25(q, titles).most_common(depth)
        ]

        # Reciprocal Rank Fusion
        for ranking in (dense, sparse, headings):

            for rank, i in enumerate(ranking, 1):

                fused[int(i)] += 1 / (10 + rank)

    return [
        dict(
            docs[i],
            score=None,
            rrf_score=score
        )
        for i, score in fused.most_common(top_k)
    ]
