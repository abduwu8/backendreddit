#!/usr/bin/env python3
"""
Demonstrate the full embedding pipeline:

Reddit comment -> clean text -> sentence-transformers embedding -> Go vector DB

Requires:
  - Go vector DB running at VECTOR_DB_URL (default http://localhost:8081)
  - sentence-transformers model downloaded (first run may download weights)

Usage:
  python scripts/demo_embedding_pipeline.py
"""

from __future__ import annotations

import asyncio
import json
import os
import sys

import httpx

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.embedding_service import EmbeddingService  # noqa: E402
from app.services.vector_service import VectorDBError, VectorRecord, VectorService  # noqa: E402
from app.utils.text_processing import chunk_comment_text  # noqa: E402


SAMPLE_COMMENT = {
    "id": "demo_comment_1",
    "thread_id": "demo_thread_1",
    "author": "helpful_dev",
    "body": "  Start with the official FastAPI docs.\n\nThey are excellent.  ",
    "score": 42,
    "parent_id": "demo_thread_1",
}


async def main() -> int:
    base_url = os.getenv("VECTOR_DB_URL", "http://localhost:8081")
    vector_service = VectorService(base_url=base_url)
    embedding_service = EmbeddingService()

    print("=== Reddit comment -> embedding -> Go vector DB ===\n")
    print("1. Input Reddit comment:")
    print(json.dumps(SAMPLE_COMMENT, indent=2))

    if not await vector_service.health_check():
        print(
            "\nGo vector DB is not reachable. Start it with: cd vector-db && go run ./cmd/server",
            file=sys.stderr,
        )
        return 1

    chunks = chunk_comment_text(
        SAMPLE_COMMENT["id"],
        SAMPLE_COMMENT["thread_id"],
        SAMPLE_COMMENT["body"],
        author=SAMPLE_COMMENT["author"],
        score=SAMPLE_COMMENT["score"],
        parent_id=SAMPLE_COMMENT["parent_id"],
    )
    if not chunks:
        print("No chunks produced after cleaning.", file=sys.stderr)
        return 1

    chunk = chunks[0]
    print("\n2. Cleaned comment text:")
    print(f"   {chunk['text']!r}")

    print(f"\n3. Generating embedding with model={embedding_service.model_name} ...")
    vector = embedding_service.generate_embedding(str(chunk["text"]))
    print(f"   dimension={len(vector)} (configured/inferred={embedding_service.dimension})")
    print(f"   sample values={vector[:5]}")

    record = VectorRecord(
        id=f"{chunk['thread_id']}:{chunk['comment_id']}:{chunk['chunk_index']}",
        thread_id=str(chunk["thread_id"]),
        comment_id=str(chunk["comment_id"]),
        vector=vector,
        metadata={
            "chunk_index": int(chunk["chunk_index"]),
            "text_preview": str(chunk["text"])[:120],
            "score": int(chunk["score"]),
            "author": str(chunk["author"]),
            "parent_id": str(chunk["parent_id"]),
        },
    )

    print("\n4. Storing vector + metadata in Go vector DB ...")
    try:
        inserted_id = await vector_service.insert_vector(record)
    except VectorDBError as exc:
        print(f"Storage failed: {exc}", file=sys.stderr)
        return 1

    print(f"   stored id={inserted_id}")

    print("\n5. Verifying stored vector via GET /vectors/{id} ...")
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(f"{base_url}/vectors/{inserted_id}")
        response.raise_for_status()
        stored = response.json()

    print("   metadata from Go vector DB:")
    print(json.dumps(stored["metadata"], indent=4))
    print(f"   vector length={len(stored['values'])}")

    print("\n6. Cleaning up demo vector ...")
    await vector_service.delete_vector(inserted_id)

    print("\nComplete flow succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
