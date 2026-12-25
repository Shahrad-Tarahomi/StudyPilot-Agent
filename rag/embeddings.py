from functools import lru_cache

from sentence_transformers import SentenceTransformer


MODEL_NAME = "intfloat/multilingual-e5-small"


@lru_cache(maxsize=1)
def get_embedding_model():

    """Load and cache the embedding model."""

    return SentenceTransformer(MODEL_NAME)


def embed_documents(texts: list[str]):

    """Convert document chunks into numerical vectors."""

    model = get_embedding_model()

    passages = [
        f"passage: {text}"
        for text in texts
    ]

    embeddings = model.encode(
        passages,
        batch_size=16,
        show_progress_bar=True,
        normalize_embeddings=True
    )

    return embeddings


def embed_query(query: str):

    """Convert a user question into a numerical vector."""

    model = get_embedding_model()

    embedding = model.encode(
        f"query: {query}",
        normalize_embeddings=True
    )

    return embedding
