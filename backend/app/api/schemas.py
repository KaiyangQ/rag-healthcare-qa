from typing import List, Optional

from pydantic import BaseModel


class QuestionRequest(BaseModel):
    question: str
    conversation_id: Optional[str] = None
    top_k: int = 5


class Source(BaseModel):
    title: str
    pmid: Optional[str] = None
    chunk_text: str
    relevance_score: float


class EvaluationMetrics(BaseModel):
    faithfulness: float
    relevance: float
    coverage: float


class AnswerResponse(BaseModel):
    answer: str
    sources: List[Source]
    model: str
    conversation_id: str
    metrics: Optional[EvaluationMetrics] = None


class IngestRequest(BaseModel):
    query: str = "Parkinson's Disease"
    max_results: int = 50


class IngestResponse(BaseModel):
    documents_ingested: int
    total_chunks: int


class HealthResponse(BaseModel):
    status: str
    documents_count: int
