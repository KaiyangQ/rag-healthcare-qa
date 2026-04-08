# RAG Healthcare Q&A

A Retrieval-Augmented Generation system for Parkinson's Disease research. Ask clinical questions and get evidence-based answers with citations from 500+ PubMed publications.

**Motivation**: Built from first-hand experience in PD research -- clinicians need fast, reliable access to the latest evidence. This system indexes PubMed literature and uses RAG to generate answers grounded in source documents, with every claim traced back to a specific publication.

## Architecture

```
                          ┌─────────────────────────────────┐
                          │         React Frontend          │
                          │   Chat UI + Source Citations     │
                          └──────────────┬──────────────────┘
                                         │ /api proxy
                          ┌──────────────▼──────────────────┐
                          │        FastAPI Backend           │
                          │                                  │
   ┌──────────┐          │  ┌──────────┐  ┌─────────────┐  │
   │  PubMed  │◄─────────┤  │ Ingestion│  │  RAG Chain   │  │
   │   API    │──────────►│  │ Pipeline │  │             │  │
   └──────────┘          │  └────┬─────┘  │ Retrieve     │  │
                          │       │        │    ↓         │  │
   ┌──────────┐          │  ┌────▼─────┐  │ Generate     │  │
   │   PDF    │──────────►│  │ Chunker  │  │    ↓         │  │
   │  Upload  │          │  └────┬─────┘  │ Evaluate     │  │
   └──────────┘          │       │        └──────┬──────┘  │
                          │  ┌────▼──────────────▼──────┐  │
                          │  │      ChromaDB             │  │
                          │  │   (Vector Store)          │  │
                          │  └──────────┬───────────────┘  │
                          │             │                   │
                          │  ┌──────────▼───────────────┐  │
                          │  │  sentence-transformers    │  │
                          │  │  (Embeddings)             │  │
                          │  └──────────────────────────┘  │
                          │             │                   │
                          │  ┌──────────▼───────────────┐  │
                          │  │  Claude API (Anthropic)   │  │
                          │  │  (Answer Generation)      │  │
                          │  └──────────────────────────┘  │
                          └─────────────────────────────────┘
```

## Features

- **RAG Pipeline**: PubMed literature retrieval, semantic chunking, vector search, LLM-powered answer generation
- **Citation Tracing**: Every answer links back to source documents via PMID
- **Multi-Turn Conversations**: Follow-up questions with context memory
- **PDF Ingestion**: Upload and index PDF research papers
- **Evaluation Metrics**: Faithfulness, relevance, and coverage scores per answer
- **React Chat UI**: Clean interface with expandable source citations

## Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM | Claude API (Anthropic) |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| Vector DB | ChromaDB (persistent, cosine similarity) |
| Backend | FastAPI (Python) |
| Frontend | React + Vite + TailwindCSS |
| Data Source | PubMed NCBI E-utilities API |
| CI/CD | GitHub Actions |
| Containerization | Docker |

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- Anthropic API key

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure
cp ../.env.example .env
# Edit .env: add your ANTHROPIC_API_KEY

# Start
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000

### Ingest Data

```bash
# Via API (with server running)
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"query": "Parkinson Disease treatment", "max_results": 100}'

# Or via CLI script (batch fetch)
python data/scripts/fetch_pubmed.py --max-results 100
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check + document count |
| POST | `/ingest` | Fetch and ingest PubMed articles |
| POST | `/ingest-pdf` | Upload and ingest a PDF file |
| POST | `/ask` | Ask a question (supports multi-turn via conversation_id) |

### Example: Ask a Question

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the biomarkers for early PD diagnosis?"}'
```

Response includes answer, sources with PMIDs, and evaluation metrics:
```json
{
  "answer": "Based on the research literature...",
  "sources": [{"title": "...", "pmid": "41730457", "relevance_score": 0.76}],
  "metrics": {"faithfulness": 0.89, "relevance": 0.74, "coverage": 1.0},
  "conversation_id": "uuid-here"
}
```

## Evaluation Metrics

Each answer is automatically evaluated:

| Metric | What It Measures |
|--------|-----------------|
| **Faithfulness** | % of answer sentences semantically supported by retrieved chunks |
| **Relevance** | Average cosine similarity between question and retrieved documents |
| **Coverage** | % of retrieved sources actually cited in the answer |

## Testing

```bash
cd backend
python -m pytest tests/ -v
```

20 tests covering: API endpoints, chunking, vector store, embeddings, evaluation metrics, conversation memory.

## Project Structure

```
rag-healthcare-qa/
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI routes and Pydantic schemas
│   │   ├── ingestion/      # PubMed fetcher, PDF parser, text chunker
│   │   ├── retrieval/      # Embeddings, ChromaDB vector store, hybrid search
│   │   ├── generation/     # Claude API client, prompt templates, RAG chain
│   │   ├── evaluation/     # Faithfulness, relevance, coverage metrics
│   │   └── conversation.py # Multi-turn conversation memory store
│   ├── tests/              # 20 unit + integration tests
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   └── src/
│       ├── components/     # ChatWindow, MessageBubble, SourcePanel, etc.
│       └── api.js          # Backend API client
├── data/
│   └── scripts/            # PubMed batch fetch CLI
├── .github/workflows/      # CI pipeline
├── docker-compose.yml
└── .env.example
```
