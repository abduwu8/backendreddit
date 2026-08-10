from contextlib import asynccontextmanager
from typing import AsyncIterator

import httpx
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.chat import router as chat_router
from app.api.threads import router as threads_router
from app.core.config import get_settings
from app.core.logging import get_logger, setup_logging

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    setup_logging()
    settings = get_settings()
    logger.info("Starting Reddit Thread Intelligence API (%s)", settings.environment)
    yield
    logger.info("Shutting down API")


app = FastAPI(
    title="Reddit Thread Intelligence API",
    version="0.1.0",
    description="Backend boilerplate for Reddit thread analysis and RAG chat.",
    lifespan=lifespan,
)

settings = get_settings()

cors_origins = [
    origin
    for origin in settings.cors_origin_list
    if origin != "chrome-extension://*"
]
allow_chrome_extension = "chrome-extension://*" in settings.cors_origin_list

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_origin_regex=r"chrome-extension://.*" if allow_chrome_extension else None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "message": "Request validation failed"},
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/ready", response_model=None)
async def health_ready():
    vector_db_url = settings.vector_db_url.rstrip("/")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{vector_db_url}/health",
                timeout=settings.vector_db_timeout_seconds,
            )
        if response.is_success:
            return {"status": "ok", "vector_db": "ok"}
    except Exception:
        pass

    return JSONResponse(
        status_code=503,
        content={"status": "unavailable", "vector_db": "unreachable"},
    )


app.include_router(threads_router)
app.include_router(chat_router)
