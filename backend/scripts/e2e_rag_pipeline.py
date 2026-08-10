#!/usr/bin/env python3
"""
End-to-end RAG pipeline verification script.

Verifies: embed -> vector insert -> search -> RAG -> (mocked) LLM answer

Usage:
    cd backend
    python scripts/e2e_rag_pipeline.py

Requires:
    - Go vector DB running at VECTOR_DB_URL (default http://localhost:8081)
    - Optional: real embedding model (sentence-transformers)
    - Does NOT call Groq unless LLM_API_KEY is set and --real-llm is passed
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

# Allow running as: python scripts/e2e_rag_pipeline.py
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.rag_service import RAGService
from app.services.vector_service import VectorRecord, VectorService


SAMPLE_THREAD_ID = "e2e_thread_1"
SAMPLE_COMMENTS = [
    ("c1", "I recommend FastAPI for building APIs quickly.", 42),
    ("c2", "Try the official Python docs first, then build a small project.", 28),
    ("c3", "Don't skip learning HTTP basics before frameworks.", 15),
]


async def run(*, use_real_llm: bool) -> None:
    embedding = EmbeddingService()
    vectors = VectorService()

    healthy = await vectors.health_check()
    if not healthy:
        print("ERROR: Vector DB is not reachable. Start it with: cd vector-db && go run ./cmd/server")
        sys.exit(1)
    print("[OK] Vector DB health check passed")

    records: list[VectorRecord] = []
    texts = [text for _, text, _ in SAMPLE_COMMENTS]
    embeddings = embedding.generate_embeddings(texts)
    print(f"[OK] Generated {len(embeddings)} embeddings (dim={len(embeddings[0])})")

    for (comment_id, text, score), vector in zip(SAMPLE_COMMENTS, embeddings, strict=True):
        records.append(
            VectorRecord(
                id=f"{SAMPLE_THREAD_ID}:{comment_id}:0",
                thread_id=SAMPLE_THREAD_ID,
                comment_id=comment_id,
                vector=vector,
                metadata={
                    "text": text,
                    "text_preview": text[:120],
                    "author": "test_user",
                    "score": score,
                    "chunk_index": 0,
                    "parent_id": "",
                },
            )
        )

    inserted = await vectors.insert_vectors(records)
    print(f"[OK] Inserted/upserted {inserted} vectors")

    if use_real_llm:
        llm = LLMService()
        rag = RAGService(llm_service=llm)
        print("  Using real Groq LLM")
    else:
        from unittest.mock import AsyncMock

        mock_llm = AsyncMock()
        mock_llm.answer_from_context.return_value = (
            "[MOCK] Based on comments, FastAPI and official docs are recommended."
        )
        rag = RAGService(llm_service=mock_llm)
        print("  Using mocked LLM (pass --real-llm to call Groq)")

    question = "What do people recommend for learning?"
    response = await rag.answer_question(SAMPLE_THREAD_ID, question, top_k=3)

    print(f"\nQuestion: {question}")
    print(f"Answer: {response.answer}")
    print(f"Sources ({len(response.sources)}):")
    for source in response.sources:
        print(
            f"  - u/{source.author} (score={source.score}, "
            f"sim={source.similarity:.2f}): {source.text[:80]}..."
        )

    # Thread isolation check
    other_results = await vectors.search_vectors(
        "other_thread_xyz",
        embeddings[0],
        top_k=5,
    )
    assert len(other_results) == 0, "Thread isolation failed — got results from wrong thread"
    print("\n[OK] Thread isolation verified")
    print("\nE2E pipeline completed successfully.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run E2E RAG pipeline test")
    parser.add_argument(
        "--real-llm",
        action="store_true",
        help="Call Groq API (requires LLM_API_KEY)",
    )
    args = parser.parse_args()
    asyncio.run(run(use_real_llm=args.real_llm))


if __name__ == "__main__":
    main()
