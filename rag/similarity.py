import numpy as np


def cosine_similarity(
    query_vector: np.ndarray,
    document_vectors: np.ndarray
) -> np.ndarray:

    """Calculate similarity between normalized vectors."""

    scores = document_vectors @ query_vector

    return scores

def get_top_k(
    scores: np.ndarray,
    k: int = 5
) -> np.ndarray:

    """Return indices of the most similar documents."""

    if k <= 0:
        raise ValueError("k must be positive.")

    indices = np.argsort(scores)[::-1]

    return indices[:k]
