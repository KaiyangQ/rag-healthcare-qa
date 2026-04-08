from app.api.schemas import AnswerResponse, Source
from app.config import settings
from app.generation.llm import LLMClient
from app.generation.prompts import RAG_SYSTEM_PROMPT, RAG_USER_PROMPT
from app.retrieval.vector_store import VectorStore


class RAGChain:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.llm = LLMClient()

    async def run(self, question: str, top_k: int = 5) -> AnswerResponse:
        """Execute the full RAG pipeline: retrieve -> generate."""
        # Step 1: Retrieve relevant chunks
        hits = self.vector_store.query(query_text=question, top_k=top_k)

        # Step 2: Build context string
        context_parts = []
        for i, hit in enumerate(hits, 1):
            pmid = hit["metadata"].get("pmid", "N/A")
            title = hit["metadata"].get("title", "Unknown")
            context_parts.append(f"[Source {i}] PMID: {pmid} | Title: {title}\n{hit['text']}")

        context = "\n\n".join(context_parts)

        # Step 3: Generate answer
        user_prompt = RAG_USER_PROMPT.format(context=context, question=question)
        answer = await self.llm.generate(
            system_prompt=RAG_SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        # Step 4: Build response with sources
        sources = [
            Source(
                title=hit["metadata"].get("title", "Unknown"),
                pmid=hit["metadata"].get("pmid"),
                chunk_text=hit["text"][:200],
                relevance_score=round(hit["score"], 4),
            )
            for hit in hits
        ]

        return AnswerResponse(answer=answer, sources=sources, model=settings.anthropic_model)
