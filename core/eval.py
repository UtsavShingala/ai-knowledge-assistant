"""
RAG query logging and metrics.

Persists a structured log of every successful /ask call to
``data/query_log.json`` and exposes aggregate metrics for the
``GET /metrics`` endpoint.

Each log entry has shape::

    {
      "timestamp":          "2026-05-22T01:30:45.123Z",
      "question":           "...",
      "latency_ms":         482,
      "retrieved_chunk_ids":["company-overview_chunk_0", ...],
      "citation_sources":   ["company-overview.md", ...],
      "answer_length":      612
    }

Writes are atomic (write-to-temp + os.replace) and serialized through a
module-level lock so concurrent /ask calls don't corrupt the file.
"""

from __future__ import annotations

import json
import logging
import os
import tempfile
import threading
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
QUERY_LOG_PATH = os.path.join(DATA_DIR, "query_log.json")

_LOCK = threading.Lock()
_TOP_SOURCES_LIMIT = 10


# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------

def _utc_iso_now() -> str:
    """ISO-8601 UTC timestamp with millisecond precision, ``...Z`` suffix."""
    now = datetime.now(timezone.utc)
    return now.strftime("%Y-%m-%dT%H:%M:%S.") + f"{now.microsecond // 1000:03d}Z"


def _load_entries(path: str = QUERY_LOG_PATH) -> list[dict]:
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        logger.warning(f"Could not read query log at {path}: {e}. Starting fresh.")
        return []
    if not isinstance(data, list):
        logger.warning(f"Query log at {path} is not a list. Starting fresh.")
        return []
    return data


def _atomic_write(entries: list[dict], path: str = QUERY_LOG_PATH) -> None:
    """Write JSON atomically via temp file + os.replace."""
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(
        prefix=".query_log_", suffix=".json.tmp", dir=directory
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2, ensure_ascii=False)
            f.write("\n")
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
        raise


# -----------------------------------------------------------------------------
# Public API
# -----------------------------------------------------------------------------

def log_query(
    question: str,
    answer: str,
    citations: list[dict],
    latency_ms: int,
    chunk_ids: list[str],
    path: str = QUERY_LOG_PATH,
) -> dict:
    """Append a single entry to the query log. Returns the persisted entry."""
    entry = {
        "timestamp": _utc_iso_now(),
        "question": question,
        "latency_ms": int(latency_ms),
        "retrieved_chunk_ids": list(chunk_ids),
        "citation_sources": [c.get("source", "") for c in citations if c.get("source")],
        "answer_length": len(answer or ""),
    }

    with _LOCK:
        entries = _load_entries(path)
        entries.append(entry)
        _atomic_write(entries, path)

    return entry


def compute_metrics(path: str = QUERY_LOG_PATH) -> dict[str, Any]:
    """
    Aggregate metrics across the entire query log.

    Returns::

        {
          "total_queries":       int,
          "avg_latency_ms":      float,
          "citation_coverage":   float,           # mean citations per query
          "top_sources":         [{"source": str, "count": int}, ...]
        }
    """
    entries = _load_entries(path)
    n = len(entries)

    if n == 0:
        return {
            "total_queries": 0,
            "avg_latency_ms": 0.0,
            "citation_coverage": 0.0,
            "top_sources": [],
        }

    total_latency = sum(int(e.get("latency_ms", 0)) for e in entries)
    total_citations = sum(len(e.get("citation_sources", [])) for e in entries)

    source_counts: dict[str, int] = {}
    for e in entries:
        for src in e.get("citation_sources", []):
            if not src:
                continue
            source_counts[src] = source_counts.get(src, 0) + 1

    top_sources = sorted(
        source_counts.items(),
        key=lambda kv: (-kv[1], kv[0]),
    )[:_TOP_SOURCES_LIMIT]

    return {
        "total_queries": n,
        "avg_latency_ms": round(total_latency / n, 2),
        "citation_coverage": round(total_citations / n, 2),
        "top_sources": [{"source": s, "count": c} for s, c in top_sources],
    }


# -----------------------------------------------------------------------------
# CLI
# -----------------------------------------------------------------------------

def main() -> None:
    m = compute_metrics()
    print(json.dumps(m, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
