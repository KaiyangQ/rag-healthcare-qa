from fastapi import APIRouter, Request, UploadFile, File

from app.api.schemas import (
    AnswerResponse,
    HealthResponse,
    IngestRequest,
    IngestResponse,
    QuestionRequest,
)
from app.generation.rag_chain import RAGChain
from app.ingestion.chunker import Chunker
from app.ingestion.pdf_parser import PDFParser
from app.ingestion.pubmed_fetcher import PubMedFetcher

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check(request: Request):
    vector_store = request.app.state.vector_store
    count = vector_store.count()
    return HealthResponse(status="ok", documents_count=count)


@router.post("/ingest", response_model=IngestResponse)
async def ingest_documents(body: IngestRequest, request: Request):
    vector_store = request.app.state.vector_store

    # Fetch from PubMed
    fetcher = PubMedFetcher()
    articles = await fetcher.search(query=body.query, max_results=body.max_results)

    # Chunk documents
    chunker = Chunker()
    all_chunks = []
    for article in articles:
        text = f"Title: {article['title']}\n\nAbstract: {article['abstract']}"
        chunks = chunker.split(text, metadata={
            "pmid": article["pmid"],
            "title": article["title"],
            "source_type": "pubmed",
        })
        all_chunks.extend(chunks)

    # Store in vector DB
    vector_store.add_documents(all_chunks)

    return IngestResponse(documents_ingested=len(articles), total_chunks=len(all_chunks))


@router.post("/ingest-pdf", response_model=IngestResponse)
async def ingest_pdf(request: Request, file: UploadFile = File(...)):
    """Ingest a PDF document into the knowledge base."""
    vector_store = request.app.state.vector_store

    import tempfile
    import os
    suffix = os.path.splitext(file.filename or "doc.pdf")[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        parser = PDFParser()
        pages = parser.extract_pages(tmp_path)
        chunker = Chunker()
        all_chunks = []
        for page in pages:
            chunks = chunker.split(
                page["text"],
                metadata={"title": file.filename, "page": page["page_number"], "source_type": "pdf"},
            )
            all_chunks.extend(chunks)

        vector_store.add_documents(all_chunks)
        return IngestResponse(documents_ingested=1, total_chunks=len(all_chunks))
    finally:
        os.unlink(tmp_path)


@router.post("/ask", response_model=AnswerResponse)
async def ask_question(body: QuestionRequest, request: Request):
    vector_store = request.app.state.vector_store
    conv_store = request.app.state.conversation_store

    # Get or create conversation
    conv_id = body.conversation_id
    if not conv_id:
        conv_id = conv_store.create()

    # Get conversation history
    history = conv_store.get_messages(conv_id)

    # Run RAG chain
    chain = RAGChain(vector_store=vector_store)
    result = await chain.run(
        question=body.question,
        top_k=body.top_k,
        conversation_history=history,
        conversation_id=conv_id,
    )

    # Save this turn to conversation history
    conv_store.add_turn(conv_id, body.question, result.answer)

    return result
