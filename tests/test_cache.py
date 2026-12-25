import numpy as np
from rag import vector_store as store, hybrid


def test_index_refresh(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB_PATH", tmp_path / "vectors.db")
    monkeypatch.setattr(hybrid, "embed_query", lambda text: np.array([1., 0.]))
    hybrid._prepare_database.cache_clear()
    hybrid._load_index.cache_clear()
    try:
        assert hybrid.hybrid_search("loops") == []
        doc = {"id": "a.pdf:1:0", "metadata": {"filename": "a.pdf"}, "text": "loops"}
        vec = np.array([[1., 0.]])
        store.add_embeddings([doc], vec)
        assert hybrid.hybrid_search("loops")[0]["text"] == "loops"
        hybrid.hybrid_search("loops")
        assert hybrid._load_index.cache_info().hits == 1
        store.add_embeddings([dict(doc, text="functions")], vec)
        assert hybrid.hybrid_search("functions")[0]["text"] == "functions"
        store.delete_document_embeddings("a.pdf")
        assert hybrid.hybrid_search("functions") == []
    finally:
        hybrid._prepare_database.cache_clear()
        hybrid._load_index.cache_clear()
