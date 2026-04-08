# RAG Healthcare Q&A

A Retrieval-Augmented Generation (RAG) system for Parkinson's Disease research literature. Ask questions about PD and get evidence-based answers with citations from PubMed publications.

## Architecture

```
User Question
      │
      ▼
  ┌─────────┐     ┌──────────────┐     ┌─────────────┐
  │ FastAPI  │────▶│ Vector Store │────▶│   Claude     │
  │  /ask    │     │  (ChromaDB)  │     │   API        │
  └─────────┘     └──────────────┘     └─────────────┘
                         ▲                     │
                         │                     ▼
                  ┌──────────────┐     ┌─────────────┐
                  │  Embeddings  │     │   Answer +   │
                  │ (sentence-   │     │   Citations  │
                  │  transformers│     └─────────────┘
                  └──────────────┘
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM | Claude API (Anthropic) |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| Vector DB | ChromaDB |
| Backend | FastAPI |
| Data Source | PubMed (NCBI E-utilities API) |
| Deployment | Docker |

## Quick Start

### 1. Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure

```bash
cp ../.env.example ../.env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 3. Ingest Data

```bash
# Fetch PubMed abstracts
python ../data/scripts/fetch_pubmed.py --query "Parkinson's Disease" --max-results 100
```

### 4. Run

```bash
uvicorn app.main:app --reload
```

### 5. Use

- Swagger UI: http://localhost:8000/docs
- Health check: `GET /health`
- Ingest documents: `POST /ingest`
- Ask a question: `POST /ask`

```bash
# Ingest PubMed articles
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"query": "Parkinson Disease treatment", "max_results": 50}'

# Ask a question
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the current treatments for Parkinson Disease?"}'
```

## Project Structure

```
rag-healthcare-qa/
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI routes and schemas
│   │   ├── ingestion/      # PubMed fetching, PDF parsing, chunking
│   │   ├── retrieval/      # Embeddings, vector store, search
│   │   └── generation/     # Claude API, prompts, RAG chain
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/               # React app (coming soon)
├── data/
│   ├── raw/                # Downloaded articles
│   ├── processed/          # Chunked documents
│   └── scripts/            # Data fetching scripts
├── docker-compose.yml
└── .env.example
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check + document count |
| POST | `/ingest` | Fetch and ingest PubMed articles |
| POST | `/ask` | Ask a question, get RAG-powered answer |
