from rag.hybrid import (
    hybrid_search,
    title,
    tokens
)
STOP_WORDS = set(
    "a an the in of is what are where how do does and to "
    "در از به و را چیست".split()
)
def rerank(
    query: str,
    english_query: str | None = None,
    top_k: int = 5
) -> list[dict]:

    """Re-rank hybrid search results."""

    candidates = hybrid_search(
        query=query,
        english_query=english_query,
        top_k=max(10, top_k)
    )

    combined_query = (
        query + " " + (english_query or "")
    )

    words = set(tokens(combined_query)) - STOP_WORDS

    for document in candidates:

        heading = set(
            tokens(title(document))
        )

        hits = len(words & heading)

        bonus = 0.06 * min(hits, 3)

        document["rerank_score"] = (
            document["rrf_score"] + bonus
        )

    ranked_documents = sorted(
        candidates,
        key=lambda doc: doc["rerank_score"],
        reverse=True
    )

    return ranked_documents[:top_k]
