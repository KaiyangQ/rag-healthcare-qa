from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.conversation import ConversationStore
from app.retrieval.vector_store import VectorStore


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.vector_store = VectorStore()
    app.state.conversation_store = ConversationStore()
    yield


app = FastAPI(
    title="RAG Healthcare Q&A",
    description="RAG-powered Q&A system for Parkinson's Disease research literature",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
