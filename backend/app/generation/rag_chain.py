from typing import List

from app.api.schemas import AnswerResponse, EvaluationMetrics, Source
from app.config import settings
from app.evaluation.metrics import RAGEvaluator
from app.generation.llm import LLMClient
from app.generation.prompts import RAG_SYSTEM_PROMPT, RAG_USER_PROMPT
from app.retrieval.vector_store import VectorStore


class RAGChain:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.llm = LLMClient()
        self.evaluator = RAGEvaluator()

    async def run(
        self,
        question: str,
        top_k: int = 5,
        conversation_history: List[dict] = None,
        conversation_id: str = "",
    ) -> AnswerResponse:
        """Execute the full RAG pipeline: retrieve -> generate -> evaluate."""
        # Step 1: Retrieve relevant chunks
        hits = self.vector_store.query(query_text=question, top_k=top_k)

        # Step 2: Build context string
        context_parts = []
        for i, hit in enumerate(hits, 1):
            pmid = hit["metadata"].get("pmid", "N/A")
            title = hit["metadata"].get("title", "Unknown")
            context_parts.append(f"[Source {i}] PMID: {pmid} | Title: {title}\n{hit['text']}")

        context = "\n\n".join(context_parts)

        # Step 3: Build messages with conversation history
        user_prompt = RAG_USER_PROMPT.format(context=context, question=question)

        messages = []
        if conversation_history:
            messages.extend(conversation_history)
        messages.append({"role": "user", "content": user_prompt})

        # Step 4: Generate answer
        answer = await self.llm.generate(
            system_prompt=RAG_SYSTEM_PROMPT,
            messages=messages,
        )

        # Step 5: Evaluate
        eval_scores = self.evaluator.evaluate(
            question=question,
            answer=answer,
            retrieved_chunks=hits,
        )

        # Step 6: Build response
        sources = [
            Source(
                title=hit["metadata"].get("title", "Unknown"),
                pmid=hit["metadata"].get("pmid"),
                chunk_text=hit["text"][:200],
                relevance_score=round(hit["score"], 4),
            )
            for hit in hits
        ]

        return AnswerResponse(
            answer=answer,
            sources=sources,
            model=settings.anthropic_model,
            conversation_id=conversation_id,
            metrics=EvaluationMetrics(
                faithfulness=round(eval_scores["faithfulness"], 4),
                relevance=round(eval_scores["relevance"], 4),
                coverage=round(eval_scores["coverage"], 4),
            ),
        )
