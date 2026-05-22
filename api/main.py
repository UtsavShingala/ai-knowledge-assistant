"""
FastAPI application for the AI Knowledge Assistant.

Endpoints:
    GET  /health     - liveness probe -> {"status": "ok"}
    POST /ask        - run RAG: retrieve + generate, return answer + citations
    POST /reindex    - re-run core.ingest and core.embed as subprocesses

Run locally:
    uvicorn api.main:app --reload --port 8000

Environment variables:
    CORS_ORIGINS    comma-separated allowed origins  (default: http://localhost:3000)
    GROQ_API_KEY    required for /ask
    GROQ_MODEL      defaults to llama3-8b-8192
"""

from __future__ import annotations

import logging
import os
import subprocess
import sys
import time
from typing import Any

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from core.eval import compute_metrics, log_query
from core.rag import GroqCallError, GroqConfigError, answer

# -----------------------------------------------------------------------------
# Logging
# -----------------------------------------------------------------------------

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("api")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# -----------------------------------------------------------------------------
# Schemas
# -----------------------------------------------------------------------------

class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, description="User question")
    top_k: int = Field(5, ge=1, le=20, description="Number of context chunks to retrieve")


class Citation(BaseModel):
    source: str
    title: str
    type: str


class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]
    latency_ms: int


class HealthResponse(BaseModel):
    status: str


class SourceCount(BaseModel):
    source: str
    count: int


class MetricsResponse(BaseModel):
    total_queries: int
    avg_latency_ms: float
    citation_coverage: float
    top_sources: list[SourceCount]


class ReindexRequest(BaseModel):
    skip_ingest: bool = False
    skip_embed: bool = False


class StepResult(BaseModel):
    status: str
    returncode: int
    duration_ms: int
    stdout_tail: str
    stderr_tail: str


class ReindexResponse(BaseModel):
    status: str
    ingest: StepResult | None = None
    embed: StepResult | None = None


# -----------------------------------------------------------------------------
# App + middleware
# -----------------------------------------------------------------------------

app = FastAPI(
    title="AI Knowledge Assistant",
    description="RAG-powered Q&A over the Verdant Edge sustainability knowledge base.",
    version="0.4.0",
)

_cors_origins = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        duration_ms = int((time.perf_counter() - start) * 1000)
        logger.exception(f"{request.method} {request.url.path} -> 500 ({duration_ms} ms)")
        raise
    duration_ms = int((time.perf_counter() - start) * 1000)
    logger.info(
        f"{request.method} {request.url.path} -> {response.status_code} ({duration_ms} ms)"
    )
    response.headers["X-Response-Time-ms"] = str(duration_ms)
    return response


# -----------------------------------------------------------------------------
# Endpoints
# -----------------------------------------------------------------------------

@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest) -> AskResponse:
    """Run the full RAG pipeline: embed -> retrieve -> generate with citations."""
    started = time.perf_counter()
    try:
        result = answer(req.question, top_k=req.top_k)
    except GroqConfigError as e:
        logger.warning(f"/ask Groq config error: {e}")
        raise HTTPException(status_code=503, detail=str(e))
    except GroqCallError as e:
        logger.warning(f"/ask Groq call failed: {e}")
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        logger.exception("/ask RAG pipeline failed")
        raise HTTPException(status_code=500, detail=f"RAG failure: {e}")

    latency_ms = int((time.perf_counter() - started) * 1000)
    sources = [c["source"] for c in result["citations"]]
    logger.info(
        f"/ask question={req.question!r} latency_ms={latency_ms} sources={sources}"
    )

    try:
        log_query(
            question=req.question,
            answer=result["answer"],
            citations=result["citations"],
            latency_ms=latency_ms,
            chunk_ids=result.get("chunk_ids", []),
        )
    except Exception as e:
        # Logging must never break the user-facing response.
        logger.warning(f"/ask failed to persist query log: {e}")

    return AskResponse(
        answer=result["answer"],
        citations=[Citation(**c) for c in result["citations"]],
        latency_ms=latency_ms,
    )


@app.get("/metrics", response_model=MetricsResponse)
def metrics() -> MetricsResponse:
    """Aggregate metrics across every logged /ask call."""
    m = compute_metrics()
    return MetricsResponse(
        total_queries=m["total_queries"],
        avg_latency_ms=m["avg_latency_ms"],
        citation_coverage=m["citation_coverage"],
        top_sources=[SourceCount(**s) for s in m["top_sources"]],
    )


@app.post("/reindex", response_model=ReindexResponse)
def reindex(
    req: ReindexRequest = Body(default_factory=ReindexRequest),
) -> ReindexResponse:
    """
    Re-run ingest and/or embed as subprocesses.

    Synchronous - returns when both steps complete (or one fails).
    """
    logger.info(f"/reindex skip_ingest={req.skip_ingest} skip_embed={req.skip_embed}")
    response: dict[str, Any] = {"status": "ok"}

    def _run(module: str) -> StepResult:
        start = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, "-m", module],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
        )
        duration_ms = int((time.perf_counter() - start) * 1000)
        return StepResult(
            status="ok" if proc.returncode == 0 else "error",
            returncode=proc.returncode,
            duration_ms=duration_ms,
            stdout_tail=proc.stdout[-2000:],
            stderr_tail=proc.stderr[-2000:],
        )

    if not req.skip_ingest:
        response["ingest"] = _run("core.ingest")
        if response["ingest"].status != "ok":
            response["status"] = "error"
            raise HTTPException(
                status_code=500,
                detail=ReindexResponse(**response).model_dump(),
            )

    if not req.skip_embed:
        # Drop cached collection so /ask sees the freshly written vectors.
        import core.retrieve as _r

        _r._collection = None

        response["embed"] = _run("core.embed")
        if response["embed"].status != "ok":
            response["status"] = "error"
            raise HTTPException(
                status_code=500,
                detail=ReindexResponse(**response).model_dump(),
            )

    return ReindexResponse(**response)
