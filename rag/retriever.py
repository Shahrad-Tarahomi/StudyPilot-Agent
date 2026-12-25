from rag.embeddings import embed_query

from rag.similarity import (
    cosine_similarity,
    get_top_k
)

from rag.vector_store import (
    initialize_database,
    load_embeddings
)


def search_documents(
    query: str,
    top_k: int = 5
) -> list[dict]:

    """Retrieve the most relevant document chunks."""

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    initialize_database()

    documents, vectors = load_embeddings()

    if not documents:
        return []

    query_vector = embed_query(query)

    scores = cosine_similarity(
        query_vector,
        vectors
    )

    top_indices = get_top_k(
        scores,
        k=top_k
    )

    results = []

    for index in top_indices:

        document = documents[index]

        results.append({
            "id": document["id"],
            "text": document["text"],
            "metadata": document["metadata"],
            "score": float(scores[index])
        })

    return results

def multi_query_search(
    query: str,
    english_query: str | None = None,
    top_k: int = 5
) -> list[dict]:

    """Search documents using multiple languages."""

    primary_query = english_query or query

    primary_results = search_documents(
        query=primary_query,
        top_k=top_k
    )

    if not english_query or query == english_query:
        return primary_results

    secondary_results = search_documents(
        query=query,
        top_k=top_k
    )

    unique_results = {}

    for pair in zip(
        primary_results,
        secondary_results
    ):

        for document in pair:

            unique_results.setdefault(
                document["id"],
                document
            )

    return list(unique_results.values())[:top_k]
