# Reddit Thread Intelligence

AI-powered Reddit thread analysis Chrome extension with RAG chat.

## Quick start (Docker — recommended)

Runs PostgreSQL, Go vector DB, and FastAPI together.

### 1. Configure environment

```powershell
# From project root
copy .env.example .env
```

Edit `.env` and set your Groq API key:

```
LLM_API_KEY=your_groq_api_key_here
```

### 2. Start all services

```powershell
docker compose up --build
```

Wait until you see the backend log: `Starting FastAPI on :8000`

Services:

| Service | URL |
|---------|-----|
| FastAPI API | http://localhost:8000 |
| API docs | http://localhost:8000/docs |
| Vector DB | http://localhost:8081 |
| PostgreSQL | localhost:5432 |

### 3. Load the Chrome extension

```powershell
cd extension
npm install
npm run build
```

In Chrome → `chrome://extensions` → **Load unpacked** → select `extension/dist`

### 4. Use on Reddit

Open any thread (`/r/.../comments/...`), click **Reddit Intelligence**, then **Analyze Thread**. After analysis completes, use **Ask this thread…**.

---

## Troubleshooting

### "Request failed (500)"

Usually means the vector DB or LLM service is unavailable. Ensure both are running:

```powershell
docker compose up --build
```

### "Cannot reach the backend"

The FastAPI server is not running. Start it:

```powershell
docker compose up --build
```

Or verify health:

```powershell
Invoke-WebRequest http://localhost:8000/health
```

Should return `{"status":"ok"}`.

After changing extension code, rebuild and reload the extension in Chrome.

### First analyze is slow

The embedding model downloads on first use (~80MB). Subsequent requests are faster.

---

## Project structure

```
redditor/
├── docker-compose.yml    # Run everything
├── extension/            # Chrome extension (React)
├── backend/              # FastAPI + RAG pipeline
└── vector-db/            # Go vector database
```

## Local development (without Docker)

See `backend/README.md` and `vector-db/README.md`.
