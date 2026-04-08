import re
from typing import List

import numpy as np

from app.retrieval.embeddings import EmbeddingModel


class RAGEvaluator:
    """Lightweight RAG evaluation metrics without heavy dependencies."""

    def __init__(self):
        self._embedding_model = None

    @property
    def embedding_model(self):
        if self._embedding_model is None:
            self._embedding_model = EmbeddingModel()
        return self._embedding_model

    def evaluate(
        self,
        question: str,
        answer: str,
        retrieved_chunks: List[dict],
    ) -> dict:
        """Compute faithfulness, relevance, and coverage metrics."""
        return {
            "faithfulness": self._faithfulness(answer, retrieved_chunks),
            "relevance": self._relevance(question, retrieved_chunks),
            "coverage": self._coverage(answer, retrieved_chunks),
        }

    def _faithfulness(self, answer: str, chunks: List[dict]) -> float:
        """What fraction of answer sentences are supported by retrieved chunks.

        For each sentence in the answer, compute max cosine similarity
        against all retrieved chunks. Average the scores.
        """
        sentences = self._split_sentences(answer)
        if not sentences or not chunks:
            return 0.0

        chunk_texts = [c["text"] for c in chunks]
        sentence_embs = self.embedding_model.embed(sentences)
        chunk_embs = self.embedding_model.embed(chunk_texts)

        sentence_arr = np.array(sentence_embs)
        chunk_arr = np.array(chunk_embs)

        # Cosine similarity matrix: (num_sentences, num_chunks)
        norms_s = np.linalg.norm(sentence_arr, axis=1, keepdims=True)
        norms_c = np.linalg.norm(chunk_arr, axis=1, keepdims=True)
        sim_matrix = (sentence_arr @ chunk_arr.T) / (norms_s * norms_c.T + 1e-8)

        # For each sentence, max similarity to any chunk
        max_sims = sim_matrix.max(axis=1)

        # Fraction of sentences with similarity > threshold (0.5)
        supported = (max_sims > 0.5).sum()
        return float(supported / len(sentences))

    def _relevance(self, question: str, chunks: List[dict]) -> float:
        """Average cosine similarity between question and retrieved chunks."""
        if not chunks:
            return 0.0

        chunk_texts = [c["text"] for c in chunks]
        q_emb = np.array(self.embedding_model.embed_query(question))
        chunk_embs = np.array(self.embedding_model.embed(chunk_texts))

        # Cosine similarity
        norms_c = np.linalg.norm(chunk_embs, axis=1)
        norm_q = np.linalg.norm(q_emb)
        sims = (chunk_embs @ q_emb) / (norms_c * norm_q + 1e-8)

        return float(np.mean(sims))

    def _coverage(self, answer: str, chunks: List[dict]) -> float:
        """What fraction of retrieved sources are actually cited in the answer."""
        if not chunks:
            return 0.0

        # Find all PMIDs cited in the answer
        cited_pmids = set(re.findall(r"PMID:\s*(\d+)", answer))

        # Count how many retrieved chunks have their PMID cited
        total = 0
        cited = 0
        for chunk in chunks:
            pmid = chunk.get("metadata", {}).get("pmid")
            if pmid:
                total += 1
                if pmid in cited_pmids:
                    cited += 1

        return float(cited / total) if total > 0 else 0.0

    def _split_sentences(self, text: str) -> List[str]:
        """Simple sentence splitting."""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 20]
