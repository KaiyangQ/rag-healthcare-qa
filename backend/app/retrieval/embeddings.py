from sentence_transformers import SentenceTransformer

from app.config import settings


class EmbeddingModel:
    def __init__(self):
        self.model = SentenceTransformer(settings.embedding_model)

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of texts."""
        embeddings = self.model.encode(texts, show_progress_bar=False)
        return embeddings.tolist()

    def embed_query(self, query: str) -> list[float]:
        """Generate embedding for a single query."""
        return self.model.encode(query, show_progress_bar=False).tolist()
