# Reddit Thread Intelligence — Backend

FastAPI backend for Reddit thread analysis, vector indexing, and RAG chat.

**Status:** MVP complete — indexing, Groq summarization, RAG chat (stateless; no persistence).

## Tech Stack

- Python 3.12+
- FastAPI + Uvicorn
- Pydantic v2 + pydantic-settings
- sentence-transformers (local embeddings)
- httpx (Go vector DB + Groq API)
- pytest

## Setup

### 1. Virtual environment

```bash
cd backend
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment variables

```bash
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

| Variable | Purpose |
|----------|---------|
| `VECTOR_DB_URL` | Go vector database base URL (default `http://localhost:8081`) |
| `VECTOR_DB_TIMEOUT_SECONDS` | HTTP timeout for vector DB calls (default `10`) |
| `LLM_API_KEY` | Groq API key (server-side only; never in the Chrome extension) |
| `LLM_MODEL` | Groq model name (default `llama-3.3-70b-versatile`) |
| `LLM_TIMEOUT_SECONDS` | HTTP timeout for Groq requests (default `30`) |
| `EMBEDDING_MODEL` | sentence-transformers model name (default `all-MiniLM-L6-v2`) |
| `EMBEDDING_DIMENSION` | Optional embedding dimension override |
| `ENVIRONMENT` | `development` / `staging` / `production` |
| `LOG_LEVEL` | Logging level |
| `CORS_ORIGINS` | Allowed origins (includes `chrome-extension://*`) |

## Deploy to Render

The repo includes a [`render.yaml`](../render.yaml) Blueprint with two services:

| Service | Type | Purpose |
|---------|------|---------|
| `redditor-vector-db` | Private (`pserv`) | Go vector DB on Render's internal network |
| `redditor-api` | Web | Public FastAPI API for the Chrome extension |

### Steps

1. Push this repo to GitHub.
2. In [Render Dashboard](https://dashboard.render.com) → **New** → **Blueprint** → connect the repo.
3. When prompted, set **`LLM_API_KEY`** (your Groq API key).
4. Wait for both services to deploy. The API URL will be `https://redditor-api-<id>.onrender.com`.
5. Verify:
   ```powershell
   Invoke-WebRequest https://redditor-api-<id>.onrender.com/health/ready
   ```
   Should return `{"status":"ok","vector_db":"ok"}`.

### Build the extension against production

```powershell
cd extension
$env:VITE_API_BASE_URL="https://redditor-api-<id>.onrender.com"
npm run build
```

Add the same URL to `extension/manifest.json` under `host_permissions`, then zip `extension/dist` for the Chrome Web Store.

### Notes

- The API uses **Standard** plan (2 GB RAM) because sentence-transformers loads ~80 MB of model weights.
- The vector DB is **in-memory** — embeddings are lost when the private service restarts.
- `VECTOR_DB_URL` from Render is `host:port` without a scheme; the backend adds `http://` automatically.

## Run locally

Terminal 1 — Go vector database:

```bash
cd vector-db
go run ./cmd/server
```

Terminal 2 — FastAPI:

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/api/v1/threads/analyze` | Index thread + AI analysis |
| `POST` | `/api/v1/threads/index` | Index comment embeddings only |
| `POST` | `/api/v1/chat` | RAG Q&A via Groq |

### Analyze thread

```json
POST /api/v1/threads/analyze
{
  "thread": { "...scraped Reddit thread..." },
  "forceRefresh": false
}
```

Returns: `summary`, `keyPoints`, `discussionSummary`, `consensus`, `disagreements`, `bestComments`, `cached`.

### Chat (RAG)

```json
POST /api/v1/chat
{
  "threadId": "t3_abc",
  "question": "What do people recommend?",
  "topK": 8
}
```

Returns: `answer`, `sources` (with `commentId`, `author`, `score`, `text`, `similarity`).

## RAG Architecture

```
User question
    ↓
FastAPI (/api/v1/chat)
    ↓
RetrievalService.retrieve_relevant_comments()
    ↓
EmbeddingService.generate_embedding()
    ↓
VectorService.search_vectors()  →  Go Vector DB (thread_id filter)
    ↓
Top-K relevant comments
    ↓
RAGService → LLMService (Groq)
    ↓
Answer + sources (sources attached server-side, not from LLM)
```

### Summary preprocessing strategy

For `/analyze`, comments are preprocessed before sending to Groq:

1. Remove deleted/empty/low-value comments
2. Rank by Reddit score
3. Select top 25 + 15 diverse mid-ranked comments (max 40)
4. Send bounded context to Groq for structured JSON analysis

This is a pragmatic MVP approach — not mathematically optimal.

### Vector DB integration

| VectorService method | Go endpoint |
|----------------------|-------------|
| `insert_vector()` | `POST /vectors` (upsert by ID) |
| `insert_vectors()` | `POST /batch` |
| `search_vectors()` | `POST /search` with `filter.thread_id` |
| `delete_vector()` | `DELETE /vectors/{id}` |

Embeddings live in the in-memory Go vector DB for the current session only.

## Tests

```bash
pytest -q
```

39 unit/integration tests (mocked LLM and vector DB).

### End-to-end pipeline script

Requires Go vector DB running:

```bash
python scripts/e2e_rag_pipeline.py           # mocked LLM
python scripts/e2e_rag_pipeline.py --real-llm  # calls Groq (needs LLM_API_KEY)
```

## Project Layout

```
backend/
├── app/
│   ├── api/           # threads.py, chat.py
│   ├── services/      # embedding, vector, retrieval, rag, llm, summary
│   ├── schemas/
│   └── utils/
├── tests/
├── scripts/           # e2e_rag_pipeline.py, demo scripts
└── requirements.txt
```
