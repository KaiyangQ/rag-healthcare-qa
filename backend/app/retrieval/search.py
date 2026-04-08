from app.retrieval.vector_store import VectorStore


class HybridSearch:
    """Combines semantic search with keyword matching for better retrieval."""

    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """Perform hybrid search combining vector similarity and keyword matching."""
        # Semantic search via vector store
        semantic_hits = self.vector_store.query(query_text=query, top_k=top_k * 2)

        # Keyword boosting: bump score for exact keyword matches
        query_terms = set(query.lower().split())
        for hit in semantic_hits:
            text_lower = hit["text"].lower()
            keyword_matches = sum(1 for term in query_terms if term in text_lower)
            hit["score"] += keyword_matches * 0.05  # small boost per keyword match

        # Re-rank and return top_k
        semantic_hits.sort(key=lambda x: x["score"], reverse=True)
        return semantic_hits[:top_k]
