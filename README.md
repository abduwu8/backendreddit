# Reddit Thread Intelligence — Backend

FastAPI + Go vector DB backend for the Reddit Thread Intelligence Chrome extension.

## Quick start (Docker)

```powershell
copy .env.example .env
# Edit .env and set LLM_API_KEY
docker compose up --build
```

| Service | URL |
|---------|-----|
| FastAPI API | http://localhost:8000 |
| API docs | http://localhost:8000/docs |
| Vector DB | http://localhost:8081 |

Health check: `GET /health/ready` (verifies vector DB connectivity).

## Deploy to Render

This repo includes a `render.yaml` Blueprint. See [backend/README.md](backend/README.md) for full deploy steps.

1. Push to GitHub
2. Render Dashboard → **New** → **Blueprint** → connect this repo
3. Set `LLM_API_KEY` when prompted

## Project structure

```
backendreddit/
├── render.yaml       # Render Blueprint (API + private vector DB)
├── docker-compose.yml
├── backend/          # FastAPI + RAG pipeline
└── vector-db/        # Go vector database
```

## Local development (without Docker)

```powershell
.\scripts\start-local.ps1
```

Or see `backend/README.md` and `vector-db/README.md`.
