# Reddit Thread Intelligence — Backend

FastAPI backend for Reddit thread analysis, vector indexing, and RAG chat.

**Status:** MVP complete — indexing, Groq summarization, RAG chat (stateless; no persistence).

## Tech Stack

- Python 3.12+
- FastAPI + Uvicorn
- Pydantic v2 + pydantic-settings
- FastEmbed (local ONNX embeddings, same all-MiniLM-L6-v2 model)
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
| `EMBEDDING_MODEL` | FastEmbed model name (default `all-MiniLM-L6-v2`, maps to `sentence-transformers/all-MiniLM-L6-v2`) |
| `EMBEDDING_DIMENSION` | Optional embedding dimension override |
| `ENVIRONMENT` | `development` / `staging` / `production` |
| `LOG_LEVEL` | Logging level |
| `CORS_ORIGINS` | Allowed origins (includes `chrome-extension://*`) |

## Deploy to Render (Web Services only)

Deploy **two Web Services** (no Private Service needed). The vector DB will have a public `*.onrender.com` URL — fine for a personal/MVP project.

| Service | Purpose |
|---------|---------|
| `redditor-vector-db` | Go vector DB (deploy first) |
| `redditor-api` | Public FastAPI API for the Chrome extension |

### Manual steps

1. **Web Service #1 — vector DB**
   - New → **Web Service** → repo `backendreddit`
   - Dockerfile: `vector-db/Dockerfile`, context: `vector-db`
   - Plan: **Free**
   - Health check: `/health`
   - Env: `VECTOR_DIMENSION=384`, `LOG_LEVEL=INFO`
   - Deploy → copy URL, e.g. `https://redditor-vector-db-xxxx.onrender.com`

2. **Web Service #2 — API**
   - New → **Web Service** → same repo
   - Dockerfile: `backend/Dockerfile`, context: `backend`
   - Plan: **Free** to start (upgrade to Standard if deploy OOMs)
   - Health check: `/health/ready`
   - Env vars:

   | Key | Value |
   |-----|-------|
   | `VECTOR_DB_URL` | `https://redditor-vector-db-xxxx.onrender.com` |
   | `LLM_API_KEY` | your Groq key |
   | `ENVIRONMENT` | `production` |
   | `CORS_ORIGINS` | `chrome-extension://*` |
   | `EMBEDDING_DIMENSION` | `384` |

3. Verify: `GET https://redditor-api-xxxx.onrender.com/health/ready` → `{"status":"ok","vector_db":"ok"}`

Or use **New → Blueprint** with the repo's `render.yaml` (sets both up automatically).

### Notes

- Free tier (512 MB) should fit the API with FastEmbed ONNX embeddings (no PyTorch).
- Vector DB is **in-memory** — data resets when that service restarts or sleeps.
- `VECTOR_DB_URL` can be hostname only; the backend adds `https://` for public hosts.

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
