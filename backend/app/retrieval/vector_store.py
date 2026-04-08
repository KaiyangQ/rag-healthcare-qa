import uuid

import chromadb

from app.config import settings
from app.retrieval.embeddings import EmbeddingModel


class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        self.collection = self.client.get_or_create_collection(
            name=settings.chroma_collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        self.embedding_model = EmbeddingModel()

    def add_documents(self, chunks: list[dict]) -> None:
        """Add document chunks to the vector store."""
        if not chunks:
            return

        texts = [c["text"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]
        ids = [str(uuid.uuid4()) for _ in chunks]
        embeddings = self.embedding_model.embed(texts)

        self.collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def query(self, query_text: str, top_k: int = 5) -> list[dict]:
        """Query the vector store and return relevant chunks."""
        query_embedding = self.embedding_model.embed_query(query_text)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        hits = []
        for i in range(len(results["ids"][0])):
            hits.append({
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "score": 1 - results["distances"][0][i],  # cosine similarity
            })
        return hits

    def count(self) -> int:
        """Return the number of documents in the store."""
        return self.collection.count()
