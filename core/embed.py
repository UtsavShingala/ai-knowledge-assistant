"""
Embedding module.

Reads ``data/chunks.json`` produced by ``core/ingest.py``, embeds every chunk
with the ``BAAI/bge-small-en-v1.5`` sentence-transformers model, and upserts
the results into a persistent ChromaDB collection at ``data/chroma_store/``.

The chunk ``id`` field is used as the ChromaDB document id, so re-running
this script updates existing entries in place rather than duplicating them.

Run:
    python -m core.embed
    # or
    python core/embed.py
"""

from __future__ import annotations

import json
import os
from typing import Any

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHUNKS_PATH = os.path.join(PROJECT_ROOT, "data", "chunks.json")
CHROMA_PATH = os.path.join(PROJECT_ROOT, "data", "chroma_store")

EMBED_MODEL_NAME = "BAAI/bge-small-en-v1.5"
COLLECTION_NAME = "knowledge_base"
BATCH_SIZE = 64


# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------

def load_chunks(path: str = CHUNKS_PATH) -> list[dict]:
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Chunks file not found at {path}. Run `python -m core.ingest` first."
        )
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _flatten_metadata(chunk: dict) -> dict[str, Any]:
    """
    ChromaDB metadata values must be primitives (str, int, float, bool).
    Tags are stored as a comma-separated string so they can be reconstructed
    on retrieval (``meta["tags"].split(",")``).
    """
    return {
        "source": chunk["source"],
        "title": chunk["title"],
        "type": chunk["type"],
        "tags": ",".join(chunk.get("tags", [])),
    }


def get_collection() -> Any:
    """Return (creating if needed) the persistent Chroma collection."""
    import chromadb

    os.makedirs(CHROMA_PATH, exist_ok=True)
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def get_model() -> Any:
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBED_MODEL_NAME)


# -----------------------------------------------------------------------------
# Orchestration
# -----------------------------------------------------------------------------

def embed_and_upsert(chunks: list[dict]) -> None:
    if not chunks:
        print("No chunks to embed - nothing to do.")
        return

    print(f"Loading embedding model: {EMBED_MODEL_NAME}")
    model = get_model()

    print(f"Opening Chroma collection '{COLLECTION_NAME}' at {CHROMA_PATH}")
    collection = get_collection()

    ids = [c["id"] for c in chunks]
    texts = [c["text"] for c in chunks]
    metadatas = [_flatten_metadata(c) for c in chunks]

    print(f"Encoding {len(texts)} chunks (batch size {BATCH_SIZE})...")
    embeddings = model.encode(
        texts,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        normalize_embeddings=True,  # recommended for BGE + cosine similarity
        convert_to_numpy=True,
    ).tolist()

    print(f"Upserting {len(ids)} vectors into Chroma...")
    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )

    print(f"Done. Collection now contains {collection.count()} vectors.")


def main() -> None:
    chunks = load_chunks()
    print(f"Loaded {len(chunks)} chunks from {CHUNKS_PATH}")
    embed_and_upsert(chunks)


if __name__ == "__main__":
    main()
