#!/usr/bin/env python3
"""
Integration script for FastAPI VectorService <-> Go vector database.

Assumes the Go vector DB is already running (default http://localhost:8081).
Start it with:
  cd vector-db && go run ./cmd/server

Usage:
  python scripts/test_vector_integration.py
"""

from __future__ import annotations

import asyncio
import os
import sys

import httpx

# Allow running from backend/ without installing as a package.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.vector_service import (  # noqa: E402
    VectorDBError,
    VectorRecord,
    VectorService,
)


def _sample_vector(seed: float) -> list[float]:
    return [seed, seed * 0.5, 1.0 - seed]


async def main() -> int:
    base_url = os.getenv("VECTOR_DB_URL", "http://localhost:8081")
    service = VectorService(base_url=base_url)

    print(f"Checking vector DB health at {base_url} ...")
    if not await service.health_check():
        print(
            "Vector DB is not reachable. Start it with: cd vector-db && go run ./cmd/server",
            file=sys.stderr,
        )
        return 1
    print("Health check passed.")

    records = [
        VectorRecord(
            id="integration:comment-a:0",
            thread_id="integration-thread",
            comment_id="comment-a",
            vector=_sample_vector(0.9),
            metadata={"chunk_index": 0, "text_preview": "first integration vector"},
        ),
        VectorRecord(
            id="integration:comment-b:0",
            thread_id="integration-thread",
            comment_id="comment-b",
            vector=_sample_vector(0.4),
            metadata={"chunk_index": 0, "text_preview": "second integration vector"},
        ),
        VectorRecord(
            id="integration:other-thread:0",
            thread_id="other-thread",
            comment_id="comment-x",
            vector=_sample_vector(0.2),
            metadata={"chunk_index": 0, "text_preview": "different thread vector"},
        ),
    ]

    try:
        print("\nInserting single vector ...")
        single_id = await service.insert_vector(records[0])
        print(f"  inserted id={single_id}")

        print("\nBatch inserting vectors ...")
        inserted = await service.batch_insert(records[1:])
        print(f"  batch inserted={inserted}")

        print("\nSearching vectors for thread 'integration-thread' ...")
        query = _sample_vector(0.85)
        results = await service.search_vectors(
            thread_id="integration-thread",
            query_vector=query,
            top_k=5,
        )
        if not results:
            print("  no results returned", file=sys.stderr)
            return 1

        print("  search results:")
        for result in results:
            print(
                f"    id={result.id} score={result.score:.4f} "
                f"metadata={result.metadata}"
            )

        print("\nDeleting test vectors ...")
        deleted = await service.delete_vectors([record.id for record in records])
        print(f"  deleted={deleted}")

    except VectorDBError as exc:
        print(f"Integration failed: {exc}", file=sys.stderr)
        return 1

    print("\nIntegration test completed successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
