"""
Document ingestion module.

Reads every Markdown file listed in ``data/raw/metadata.json``, cleans the
text, splits it into token-level chunks aligned with the embedding model's
tokenizer (BAAI/bge-small-en-v1.5), and writes the result to
``data/chunks.json``.

Each chunk record has the shape:

    {
      "id":     "<stem>_chunk_<n>",
      "text":   "...",
      "source": "filename.md",
      "title":  "...",
      "tags":   [...],
      "type":   "..."
    }

Run:
    python -m core.ingest
    # or
    python core/ingest.py
"""

from __future__ import annotations

import json
import os
import re
from typing import Any

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(PROJECT_ROOT, "data", "raw")
METADATA_PATH = os.path.join(RAW_DIR, "metadata.json")
CHUNKS_PATH = os.path.join(PROJECT_ROOT, "data", "chunks.json")

EMBED_MODEL_NAME = "BAAI/bge-small-en-v1.5"
CHUNK_SIZE = 500       # tokens per chunk
CHUNK_OVERLAP = 50     # tokens of overlap between consecutive chunks

# Lazy tokenizer singleton so importing this module is cheap.
_TOKENIZER: Any = None


def get_tokenizer() -> Any:
    """Return a cached fast tokenizer for the embedding model."""
    global _TOKENIZER
    if _TOKENIZER is None:
        from transformers import AutoTokenizer

        _TOKENIZER = AutoTokenizer.from_pretrained(EMBED_MODEL_NAME, use_fast=True)
    return _TOKENIZER


# -----------------------------------------------------------------------------
# Cleaning
# -----------------------------------------------------------------------------

def clean_text(text: str) -> str:
    """
    Normalize whitespace while preserving markdown structure.

    - Normalize line endings to ``\\n``.
    - Collapse runs of spaces/tabs.
    - Trim trailing whitespace on every line.
    - Collapse three or more consecutive blank lines to a single blank line.
    - Strip leading/trailing whitespace from the document.
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# -----------------------------------------------------------------------------
# Chunking
# -----------------------------------------------------------------------------

def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    """
    Split ``text`` into chunks of ``chunk_size`` tokens with ``overlap``
    tokens of overlap between consecutive chunks.

    Uses the embedding model's fast tokenizer with offset mapping so the
    returned chunks contain slices of the original text (preserving case,
    markdown, and punctuation) rather than detokenized strings.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be in [0, chunk_size)")

    tokenizer = get_tokenizer()
    encoded = tokenizer(
        text,
        add_special_tokens=False,
        return_offsets_mapping=True,
        truncation=False,
    )
    offsets: list[tuple[int, int]] = encoded["offset_mapping"]
    if not offsets:
        return []

    stride = chunk_size - overlap
    chunks: list[str] = []

    for start in range(0, len(offsets), stride):
        end = min(start + chunk_size, len(offsets))
        char_start = offsets[start][0]
        char_end = offsets[end - 1][1]
        slice_ = text[char_start:char_end].strip()
        if slice_:
            chunks.append(slice_)
        if end >= len(offsets):
            break

    return chunks


# -----------------------------------------------------------------------------
# Orchestration
# -----------------------------------------------------------------------------

def _stem(filename: str) -> str:
    return os.path.splitext(filename)[0]


def load_metadata() -> list[dict]:
    """Load the metadata index produced by ``data/synth_data.py``."""
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def build_chunks() -> list[dict]:
    """Read every document in the metadata index and return a flat chunk list."""
    metadata = load_metadata()
    all_chunks: list[dict] = []

    for entry in metadata:
        filename = entry["filename"]
        path = os.path.join(RAW_DIR, filename)
        if not os.path.exists(path):
            print(f"  ! missing file, skipping: {filename}")
            continue

        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()

        cleaned = clean_text(raw)
        pieces = chunk_text(cleaned)
        stem = _stem(filename)

        for i, piece in enumerate(pieces):
            all_chunks.append(
                {
                    "id": f"{stem}_chunk_{i}",
                    "text": piece,
                    "source": filename,
                    "title": entry["title"],
                    "tags": entry["tags"],
                    "type": entry["type"],
                }
            )

        print(f"  - {filename:<40} -> {len(pieces)} chunk(s)")

    return all_chunks


def save_chunks(chunks: list[dict], path: str = CHUNKS_PATH) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)
        f.write("\n")


def main() -> None:
    print(f"Reading documents from: {RAW_DIR}")
    chunks = build_chunks()
    save_chunks(chunks)
    print()
    print(f"Wrote {len(chunks)} chunks to: {CHUNKS_PATH}")


if __name__ == "__main__":
    main()
