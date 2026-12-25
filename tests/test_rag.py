import pytest
import numpy as np

from rag.chunker import chunk_text
from rag.similarity import cosine_similarity, get_top_k


def test_chunking():

    result = chunk_text("ABCDEFGHIJ", 5, 0)

    assert result == ["ABCDE", "FGHIJ"]


def test_overlap():

    result = chunk_text("ABCDEFGH", 5, 2)

    assert result == ["ABCDE", "DEFGH"]


def test_empty_text():

    assert chunk_text("") == []


def test_invalid_overlap():

    with pytest.raises(ValueError):

        chunk_text("Hello", 5, 5)


def test_similarity():

    query = np.array([1.0, 0.0])

    documents = np.array([
        [1.0, 0.0],
        [0.0, 1.0]
    ])

    scores = cosine_similarity(query, documents)

    assert np.allclose(scores, [1.0, 0.0])


def test_top_k():

    scores = np.array([0.2, 0.9, 0.5])

    result = get_top_k(scores, 2)

    assert list(result) == [1, 2]
