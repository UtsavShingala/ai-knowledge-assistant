"""
Retrieval-Augmented Generation (RAG) orchestration using Groq.

Pipeline:
    1. retrieve.retrieve()   -> top-k chunks from ChromaDB
    2. build_messages()      -> system + user messages with numbered context
    3. call_groq()           -> Groq chat-completions API
    4. answer()              -> {"answer": str, "citations": [...], ...}

The ``citations`` field is the de-duplicated list of source documents that
were made available to the LLM, in retrieval order. Each citation has shape
``{"source": "<filename>", "title": "<title>", "type": "<type>"}``.

Environment variables (loaded from .env if present):
    GROQ_API_KEY    required
    GROQ_MODEL      defaults to "llama-3.1-8b-instant"

CLI:
    python -m core.rag "How do I submit a science based target to SBTi?"
"""

from __future__ import annotations

import os
import time
from typing import Any

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # python-dotenv is optional at import time
    pass

from core.retrieve import retrieve

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
GROQ_TEMPERATURE = float(os.getenv("GROQ_TEMPERATURE", "0.2"))
GROQ_MAX_TOKENS = int(os.getenv("GROQ_MAX_TOKENS", "1024"))
GROQ_TIMEOUT = float(os.getenv("GROQ_TIMEOUT", "60"))

DEFAULT_TOP_K = 5

SYSTEM_PROMPT = """You are the AI Knowledge Assistant for Verdant Edge Consulting, a sustainability advisory firm.

Answer the user's question using ONLY the numbered context passages provided.

Rules:
1. If the context does not contain the answer, reply exactly:
   "I don't have enough information in the knowledge base to answer that."
   Do not invent facts, names, numbers, or sources.
2. Cite sources inline using square-bracket numbers like [1], [2], matching the
   passage numbers below. Every factual claim must carry at least one citation.
3. Be concise and direct. Prefer short paragraphs or bullet points.
4. Do not mention "the context", "the passages", or "the documents" - just
   answer the question and cite.
5. If multiple passages support a claim, cite them together like [1][3]."""

USER_TEMPLATE = """# Context

{context}

# Question

{question}"""

NO_CONTEXT_ANSWER = "I don't have enough information in the knowledge base to answer that."


# -----------------------------------------------------------------------------
# Errors
# -----------------------------------------------------------------------------

class GroqConfigError(RuntimeError):
    """Raised when GROQ_API_KEY is missing or the SDK isn't installed."""


class GroqCallError(RuntimeError):
    """Raised when a Groq API call fails."""


# -----------------------------------------------------------------------------
# Prompt construction
# -----------------------------------------------------------------------------

def _format_context(hits: list[dict]) -> str:
    if not hits:
        return "(no relevant context found)"
    blocks = []
    for i, h in enumerate(hits, start=1):
        header = f"[{i}] source: {h['source']} | title: {h['title']} | type: {h['type']}"
        blocks.append(f"{header}\n{h['text']}")
    return "\n\n---\n\n".join(blocks)


def build_messages(question: str, hits: list[dict]) -> list[dict]:
    """Render context + question into the Groq chat-messages format."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT.strip()},
        {
            "role": "user",
            "content": USER_TEMPLATE.format(
                context=_format_context(hits),
                question=question.strip(),
            ),
        },
    ]


def _unique_citations(hits: list[dict]) -> list[dict]:
    """De-duplicate hits by ``source``, preserving retrieval order."""
    seen: set[str] = set()
    citations: list[dict] = []
    for h in hits:
        src = h.get("source", "")
        if not src or src in seen:
            continue
        seen.add(src)
        citations.append(
            {
                "source": src,
                "title": h.get("title", ""),
                "type": h.get("type", ""),
            }
        )
    return citations


# -----------------------------------------------------------------------------
# Groq client
# -----------------------------------------------------------------------------

_groq_client: Any = None


def get_groq_client() -> Any:
    """Return a cached Groq client. Lazy so importing this module is cheap."""
    global _groq_client
    if _groq_client is not None:
        return _groq_client

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise GroqConfigError(
            "GROQ_API_KEY is not set. Add it to your .env file or environment."
        )

    try:
        from groq import Groq
    except ImportError as e:
        raise GroqConfigError(
            "The 'groq' package is not installed. Run `pip install groq`."
        ) from e

    _groq_client = Groq(api_key=api_key, timeout=GROQ_TIMEOUT)
    return _groq_client


def call_groq(
    messages: list[dict],
    model: str = GROQ_MODEL,
    temperature: float = GROQ_TEMPERATURE,
    max_tokens: int = GROQ_MAX_TOKENS,
) -> str:
    """Call Groq's chat-completions API and return the generated text."""
    client = get_groq_client()
    try:
        chat = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
    except Exception as e:
        raise GroqCallError(f"Groq API call failed: {e}") from e

    if not chat.choices:
        raise GroqCallError("Groq returned no choices.")
    content = chat.choices[0].message.content or ""
    return content.strip()


# -----------------------------------------------------------------------------
# Public API
# -----------------------------------------------------------------------------

def answer(
    question: str,
    top_k: int = DEFAULT_TOP_K,
    filters: dict | None = None,
) -> dict:
    """
    Run the full retrieve -> generate pipeline.

    Returns:
        {
          "answer":      str,
          "citations":   list[{"source", "title", "type"}],
          "chunk_ids":   list[str],          # ordered chunk ids from retrieval
          "model":       str,
          "retrieve_ms": int,
          "generate_ms": int
        }
    """
    t0 = time.perf_counter()
    hits = retrieve(question, top_k=top_k, filters=filters)
    t_retrieve = time.perf_counter() - t0

    if not hits:
        return {
            "answer": NO_CONTEXT_ANSWER,
            "citations": [],
            "chunk_ids": [],
            "model": GROQ_MODEL,
            "retrieve_ms": int(t_retrieve * 1000),
            "generate_ms": 0,
        }

    messages = build_messages(question, hits)

    t1 = time.perf_counter()
    text = call_groq(messages)
    t_generate = time.perf_counter() - t1

    return {
        "answer": text or NO_CONTEXT_ANSWER,
        "citations": _unique_citations(hits),
        "chunk_ids": [h["id"] for h in hits],
        "model": GROQ_MODEL,
        "retrieve_ms": int(t_retrieve * 1000),
        "generate_ms": int(t_generate * 1000),
    }


# -----------------------------------------------------------------------------
# CLI
# -----------------------------------------------------------------------------

def main() -> None:
    import sys

    question = " ".join(sys.argv[1:]).strip() or "How do I submit a science based target to SBTi?"
    print(f"Question: {question}\n")
    result = answer(question)
    print("Answer:")
    print(result["answer"])
    print(
        f"\nModel: {result['model']}   "
        f"retrieve={result['retrieve_ms']}ms  generate={result['generate_ms']}ms"
    )
    print("\nCitations:")
    for c in result["citations"]:
        print(f"  - {c['source']:<38} ({c['type']})  {c['title']}")


if __name__ == "__main__":
    main()
