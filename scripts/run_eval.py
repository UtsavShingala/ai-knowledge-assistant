"""
Eval runner.

Posts every question in ``data/eval_questions.json`` to the running FastAPI
backend (``POST /ask``), prints a per-question results table, and writes an
aggregate summary to ``data/eval_results.json``.

Usage:
    python scripts/run_eval.py

Environment variables:
    API_URL          base URL of the backend  (default: http://localhost:8001)
    EVAL_TIMEOUT     per-request timeout seconds (default: 120)
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone

import requests

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
QUESTIONS_PATH = os.path.join(DATA_DIR, "eval_questions.json")
RESULTS_PATH = os.path.join(DATA_DIR, "eval_results.json")

API_URL = os.getenv("API_URL", "http://localhost:8001").rstrip("/")
TIMEOUT = float(os.getenv("EVAL_TIMEOUT", "120"))


def _utc_iso_now() -> str:
    now = datetime.now(timezone.utc)
    return now.strftime("%Y-%m-%dT%H:%M:%S.") + f"{now.microsecond // 1000:03d}Z"


def _truncate(s: str, n: int) -> str:
    s = s.replace("\n", " ").strip()
    return s if len(s) <= n else s[: n - 1] + "..."


def _ask(question: str) -> dict:
    """POST one question to /ask, return the JSON response."""
    r = requests.post(
        f"{API_URL}/ask",
        json={"question": question},
        timeout=TIMEOUT,
    )
    if not r.ok:
        try:
            detail = r.json().get("detail", r.text)
        except Exception:
            detail = r.text
        raise RuntimeError(f"HTTP {r.status_code}: {detail}")
    return r.json()


def _check_backend() -> None:
    try:
        r = requests.get(f"{API_URL}/health", timeout=5)
        r.raise_for_status()
    except Exception as e:
        print(f"ERROR: backend health check failed at {API_URL}/health: {e}", file=sys.stderr)
        print(
            "  Start it with:  .venv\\Scripts\\python.exe -m uvicorn api.main:app --port 8001",
            file=sys.stderr,
        )
        sys.exit(2)


def main() -> int:
    if not os.path.exists(QUESTIONS_PATH):
        print(f"ERROR: eval questions not found at {QUESTIONS_PATH}", file=sys.stderr)
        return 2

    with open(QUESTIONS_PATH, "r", encoding="utf-8") as f:
        questions = json.load(f)

    print(f"Running {len(questions)} eval questions against {API_URL}")
    _check_backend()
    print()

    header = f"{'#':<4} {'ID':<6} {'Status':<8} {'Latency':>10} {'Cites':>6} {'Hit':<5} Question"
    print(header)
    print("-" * len(header))

    results: list[dict] = []
    started_at = _utc_iso_now()
    wall_start = time.perf_counter()

    for i, q in enumerate(questions, start=1):
        qid = q.get("id", f"q{i:02d}")
        question = q["question"]
        expected = q.get("expected_source")

        try:
            data = _ask(question)
            cited_sources = [c["source"] for c in data.get("citations", [])]
            expected_hit = (
                expected is not None and expected in cited_sources
            )
            entry = {
                "id": qid,
                "question": question,
                "category": q.get("category"),
                "expected_source": expected,
                "status": "ok",
                "latency_ms": data["latency_ms"],
                "citation_count": len(cited_sources),
                "citation_sources": cited_sources,
                "expected_source_hit": expected_hit,
                "answer_length": len(data["answer"]),
                "answer_snippet": data["answer"][:200],
            }
            hit_mark = "yes" if expected_hit else ("n/a" if expected is None else "no")
            print(
                f"{i:<4} {qid:<6} {'ok':<8} {entry['latency_ms']:>9}ms "
                f"{entry['citation_count']:>6} {hit_mark:<5} {_truncate(question, 50)}"
            )
        except Exception as e:
            entry = {
                "id": qid,
                "question": question,
                "category": q.get("category"),
                "expected_source": expected,
                "status": "error",
                "error": str(e),
            }
            print(
                f"{i:<4} {qid:<6} {'error':<8} {'-':>11} {'-':>6} {'-':<5} "
                f"{_truncate(question, 50)}  ({_truncate(str(e), 60)})"
            )

        results.append(entry)

    wall_ms = int((time.perf_counter() - wall_start) * 1000)

    ok = [r for r in results if r["status"] == "ok"]
    hits = [r for r in ok if r.get("expected_source_hit")]
    n_ok = len(ok)
    avg_latency = round(sum(r["latency_ms"] for r in ok) / n_ok, 2) if n_ok else 0.0
    avg_cites = round(sum(r["citation_count"] for r in ok) / n_ok, 2) if n_ok else 0.0
    hit_rate = round(len(hits) / n_ok, 3) if n_ok else 0.0

    summary = {
        "ran_at": started_at,
        "api_url": API_URL,
        "total": len(results),
        "ok": n_ok,
        "failed": len(results) - n_ok,
        "expected_source_hits": len(hits),
        "expected_source_hit_rate": hit_rate,
        "avg_latency_ms": avg_latency,
        "avg_citations": avg_cites,
        "wall_clock_ms": wall_ms,
        "results": results,
    }

    print()
    print("Summary")
    print(f"  total:                  {summary['total']}")
    print(f"  ok / failed:            {summary['ok']} / {summary['failed']}")
    print(f"  expected source hits:   {summary['expected_source_hits']} / {summary['ok']}  ({hit_rate * 100:.1f}%)")
    print(f"  avg latency:            {summary['avg_latency_ms']} ms")
    print(f"  avg citations / query:  {summary['avg_citations']}")
    print(f"  wall clock:             {wall_ms} ms")

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"\nSaved results to: {RESULTS_PATH}")
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
