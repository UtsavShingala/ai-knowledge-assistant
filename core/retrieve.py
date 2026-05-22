"""
Retrieval module.

Embeds an incoming query with the same model used at index time
(``BAAI/bge-small-en-v1.5``, L2-normalized) and queries the persistent
ChromaDB collection populated by ``core/embed.py``.

Returns a list of hit dicts:

    {
      "id":       "<chunk id>",
      "text":     "...",
      "source":   "filename.md",
      "title":    "...",
      "type":     "faq|service|sop|guide",
      "tags":     [...],
      "distance": float,         # cosine distance (lower is better)
      "score":    float,         # 1 - distance (higher is better)
      "rank":     int            # 1-based position in result list
    }

Optional metadata filters use ChromaDB's ``where`` clause, e.g.:

    retrieve("data privacy", filters={"type": "faq"})
    retrieve("scope 3", filters={"type": {"$in": ["guide", "service"]}})

Run from CLI:
    python -m core.retrieve "How do you review a calculation workbook?"
"""

from __future__ import annotations

import os
from typing import Any

# -----------------------------------------------------------------------------
# Configuration (kept aligned with core/embed.py)
# -----------------------------------------------------------------------------

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROMA_PATH = os.path.join(PROJECT_ROOT, "data", "chroma_store")

EMBED_MODEL_NAME = "BAAI/bge-small-en-v1.5"
COLLECTION_NAME = "knowledge_base"
DEFAULT_TOP_K = 5

# Lazy singletons - importing this module is cheap; the model and Chroma
# client are only loaded on first retrieve() call.
_model: Any = None
_collection: Any = None


def get_model() -> Any:
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(EMBED_MODEL_NAME)
    return _model


def get_collection() -> Any:
    global _collection
    if _collection is None:
        import chromadb

        client = chromadb.PersistentClient(path=CHROMA_PATH)
        _collection = client.get_collection(COLLECTION_NAME)
    return _collection


# -----------------------------------------------------------------------------
# Public API
# -----------------------------------------------------------------------------

def retrieve(
    query: str,
    top_k: int = DEFAULT_TOP_K,
    filters: dict | None = None,
) -> list[dict]:
    """Embed ``query`` and return the top-k most similar chunks."""
    if not query or not query.strip():
        return []

    model = get_model()
    collection = get_collection()

    # BGE recommends L2-normalized embeddings paired with cosine similarity.
    query_embedding = model.encode(
        [query],
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).tolist()

    kwargs: dict[str, Any] = {
        "query_embeddings": query_embedding,
        "n_results": top_k,
    }
    if filters:
        kwargs["where"] = filters

    results = collection.query(**kwargs)

    # Chroma returns nested lists (one entry per query); we only ever query one.
    ids = results["ids"][0]
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    dists = results["distances"][0]

    hits: list[dict] = []
    for rank, (doc_id, doc, meta, dist) in enumerate(zip(ids, docs, metas, dists), start=1):
        tags_str = meta.get("tags", "") or ""
        hits.append(
            {
                "id": doc_id,
                "text": doc,
                "source": meta.get("source", ""),
                "title": meta.get("title", ""),
                "type": meta.get("type", ""),
                "tags": [t for t in tags_str.split(",") if t],
                "distance": float(dist),
                "score": 1.0 - float(dist),
                "rank": rank,
            }
        )

    return hits


# -----------------------------------------------------------------------------
# CLI
# -----------------------------------------------------------------------------

def main() -> None:
    import sys

    query = " ".join(sys.argv[1:]).strip() or "How do you review a calculation workbook?"
    hits = retrieve(query, top_k=5)
    print(f"Query: {query}")
    print(f"Hits:  {len(hits)}")
    print("-" * 80)
    for h in hits:
        print(
            f"#{h['rank']}  dist={h['distance']:.4f}  score={h['score']:.4f}  "
            f"{h['source']:<38} [{h['type']}]"
        )
        snippet = h["text"].replace("\n", " ")[:140]
        print(f"     {snippet}...")
        print()


if __name__ == "__main__":
    main()
