from functools import lru_cache

from sentence_transformers import CrossEncoder

from rag.hybrid import hybrid_search


MODEL_NAME = "Horizon-Labs/multilingual-reranker-small"


@lru_cache(maxsize=1)
def get_cross_encoder():

    """Load and cache the reranking model."""

    return CrossEncoder(
        MODEL_NAME,
        max_length=384
    )


def cross_rerank(
    query: str,
    english_query: str | None = None,
    top_k: int = 5
) -> list[dict]:

    """Re-rank retrieved documents using a neural network."""

    if top_k < 1:
        raise ValueError("top_k must be positive.")

    docs = hybrid_search(
        query=query,
        english_query=english_query,
        top_k=max(10, top_k)
    )

    if not docs:
        return []

    model = get_cross_encoder()

    pairs = [
        (query, doc["text"])
        for doc in docs
    ]

    scores = model.predict(
        pairs,
        batch_size=8,
        show_progress_bar=False
    )

    for doc, score in zip(docs, scores, strict=True):

        doc["cross_score"] = float(score)

    docs.sort(
        key=lambda doc: doc["cross_score"],
        reverse=True
    )

    return docs[:top_k]
