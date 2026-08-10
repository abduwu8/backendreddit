# Reddit Thread Intelligence — Vector Database (Go)

Single-node, in-memory vector database foundation for Reddit comment embeddings.

**This is not a distributed database yet.** Search is **exact brute-force linear scan**, not ANN.

## What it supports today

- Insert, get, delete vectors by ID
- Batch insert (`POST /batch`)
- Cosine similarity search with top-K (`POST /search`)
- Thread-safe in-memory storage (`sync.RWMutex`)
- HTTP API via `net/http`
- Config via environment variables
- Placeholder `cluster.Node` type for future sharding/replication

## What it does **not** support yet

- HNSW / ANN indexes
- Persistent storage
- Sharding, replication, Raft, gossip, Kubernetes
- Distributed search

## Why cosine similarity?

Embeddings from modern models are typically L2-normalized or work well with cosine distance for semantic nearest-neighbor retrieval. Cosine similarity measures directional alignment independent of magnitude, which is a common default for text embeddings.

## Project layout

```
vector-db/
├── cmd/server/main.go       # HTTP server entrypoint
├── internal/
│   ├── vector/              # Vector type + cosine similarity
│   ├── storage/             # Store interface + in-memory map
│   ├── index/               # Index interface + brute-force search
│   ├── api/                 # HTTP handlers and routes
│   └── cluster/             # Future distributed node placeholder
├── Dockerfile
└── README.md
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `8081` | HTTP listen port |
| `VECTOR_DIMENSION` | `0` | Fixed dimension (0 = infer from first insert) |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARN`, `ERROR` |

## Run locally

```bash
cd vector-db
go mod tidy
go run ./cmd/server
```

Server listens on `http://localhost:8081`.

## Run tests

```bash
go test ./...
```

## Docker

```bash
docker build -t reddit-vector-db .
docker run -p 8081:8081 reddit-vector-db
```

## API

### `GET /health`

```json
{ "status": "ok" }
```

### `POST /vectors`

```json
{
  "id": "comment_123",
  "values": [0.1, 0.2, 0.3],
  "metadata": {
    "thread_id": "abc",
    "score": "42"
  }
}
```

### `GET /vectors/{id}`

Returns the stored vector.

### `DELETE /vectors/{id}`

Deletes a vector (`204 No Content`).

### `POST /search`

Exact linear scan — **not ANN**.

```json
{
  "vector": [0.1, 0.2, 0.3],
  "top_k": 5
}
```

Response:

```json
{
  "results": [
    {
      "id": "comment_123",
      "score": 0.94,
      "metadata": { "thread_id": "abc" }
    }
  ]
}
```

### `POST /batch`

```json
{
  "vectors": [
    { "id": "a", "values": [1, 0, 0], "metadata": {} },
    { "id": "b", "values": [0, 1, 0], "metadata": {} }
  ]
}
```

## Data flow

```
HTTP request
    → api/handlers.go
    → index/BruteForceIndex
    → storage/MemoryStore (map + RWMutex)
    → vector/CosineSimilarity (search only)
    → sorted top-K results
```

## FastAPI integration (future)

The Python backend (`backend/app/services/vector_service.py`) will call this service at `VECTOR_DB_URL` (default `http://localhost:8081`):

| FastAPI method | Go endpoint |
|----------------|-------------|
| `insert_vectors()` | `POST /batch` |
| `search_vectors()` | `POST /search` |
| per-thread delete (future) | iterate metadata or add bulk delete endpoint |

Example search from FastAPI:

```python
await client.post(f"{VECTOR_DB_URL}/search", json={
    "vector": query_embedding,
    "top_k": 5,
})
```

Filter by `thread_id` in application code (or add metadata filters later).

## Future roadmap

1. **HNSW / ANN index** — sub-linear search for large corpora
2. **Persistent storage** — disk-backed `Store` implementation
3. **Metadata filters** — restrict search to `thread_id`
4. **Bulk delete by thread** — for re-indexing
5. **Sharding** — partition vectors by `thread_id` or hash ring
6. **Replication** — leader/replica nodes using `cluster.Node`
7. **Distributed search** — fan-out queries across shards

## Search note

`BruteForceIndex.Search` compares the query against **every** stored vector. This is correct exact search suitable for development and small datasets. It will not scale to millions of vectors without an ANN layer.
