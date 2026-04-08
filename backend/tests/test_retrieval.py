import tempfile
import shutil

import chromadb

from app.retrieval.embeddings import EmbeddingModel
from app.retrieval.vector_store import VectorStore


def test_embedding_model_produces_vectors():
    model = EmbeddingModel()
    result = model.embed(["Parkinson's Disease treatment"])
    assert len(result) == 1
    assert len(result[0]) > 0  # non-empty vector


def test_embedding_query_returns_single_vector():
    model = EmbeddingModel()
    result = model.embed_query("dopamine levels")
    assert isinstance(result, list)
    assert len(result) > 0


def test_vector_store_add_and_query():
    """Test that documents can be added and retrieved."""
    tmp_dir = tempfile.mkdtemp()
    try:
        # Create an isolated vector store
        client = chromadb.PersistentClient(path=tmp_dir)
        store = VectorStore.__new__(VectorStore)
        store.client = client
        store.collection = client.get_or_create_collection(
            name="test_collection",
            metadata={"hnsw:space": "cosine"},
        )
        store.embedding_model = EmbeddingModel()

        # Add documents
        chunks = [
            {"text": "Levodopa is the gold standard treatment for Parkinson's Disease",
             "metadata": {"pmid": "111", "title": "Treatment Review"}},
            {"text": "Deep brain stimulation targets the subthalamic nucleus",
             "metadata": {"pmid": "222", "title": "DBS Study"}},
        ]
        store.add_documents(chunks)
        assert store.count() == 2

        # Query
        results = store.query("What is the main drug for Parkinson's?", top_k=2)
        assert len(results) == 2
        # First result should be about levodopa (more relevant)
        assert "levodopa" in results[0]["text"].lower() or "treatment" in results[0]["text"].lower()
    finally:
        shutil.rmtree(tmp_dir)
