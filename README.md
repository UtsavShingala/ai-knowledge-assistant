# AI Knowledge Assistant

A Retrieval-Augmented Generation (RAG) assistant that ingests your
documents (PDF, DOCX, HTML, CSV, plain text, web pages), indexes them
into a local vector store, and answers natural-language questions with
citations to the source material.

## Demo Video - https://drive.google.com/drive/folders/1j6gllQ0nPVbpIMh1y4kvN0_L_2qrFPLu

## Architecture

End-to-end pipeline from source documents to the chat UI:

```
  Documents        Ingest          Chunk           Embed          ChromaDB
 (data/raw/)   (core/ingest)  (core/ingest)   (core/embed)   (data/chroma_store)
      |              |              |              |                 |
      v              v              v              v                 v
  +--------+    +---------+    +---------+    +---------+      +-----------+
  | .md    | -> |  clean  | -> | 500 tok | -> | BGE     | ---> | knowledge |
  | files  |    |  text   |    | chunks  |    | vectors |      | _base     |
  +--------+    +---------+    +---------+    +---------+      +-----+-----+
                                                                      |
                                                                      | cosine search
                                                                      v
  +--------+    +---------+    +-------------+    +---------+    +-----------+
  | Next.js| <- | FastAPI | <- | Groq LLM    | <- | retrieve| <- | top-k     |
  | UI     |    | /ask    |    | llama-3.1   |    | (core/) |    | chunks    |
  +--------+    +---------+    +-------------+    +---------+    +-----------+
   ui/           api/main.py      core/rag.py      core/retrieve.py
```

**Flow:** Documents → Ingest → Chunk → Embed → ChromaDB → Retrieve → LLM (Groq) → API → UI

| Stage | Module | Output |
|---|---|---|
| Documents | `data/raw/` | Source `.md` files + `metadata.json` |
| Ingest | `core/ingest.py` | Cleaned text per document |
| Chunk | `core/ingest.py` | `data/chunks.json` (500-token windows, 50 overlap) |
| Embed | `core/embed.py` | Vectors via `BAAI/bge-small-en-v1.5` |
| ChromaDB | `data/chroma_store/` | Persistent vector index (`knowledge_base`) |
| Retrieve | `core/retrieve.py` | Top-k similar chunks for a query |
| LLM (Groq) | `core/rag.py` | Grounded answer + citations |
| API | `api/main.py` | `POST /ask`, `GET /metrics`, `POST /reindex` |
| UI | `ui/` | Chat interface at `localhost:3000` |

**Offline / batch path** (indexing): Documents → Ingest → Chunk → Embed → ChromaDB

**Online / query path** (Q&A): User question → Retrieve → ChromaDB → LLM (Groq) → API → UI


## Project structure

```
ai-knowledge-assistant/
├── core/                 # RAG pipeline building blocks
│   ├── ingest.py         # load + parse + chunk documents
│   ├── embed.py          # sentence-transformers + ChromaDB upsert
│   ├── retrieve.py       # vector similarity search
│   └── rag.py            # retrieval + LLM answer generation
├── api/
│   └── main.py           # FastAPI app exposing /ingest, /query, etc.
├── ui/                   # Next.js front-end (chat interface)
├── scheduler/
│   └── sync_job.py       # background job to refresh the index
├── data/                 # local vector store + ingested docs (gitignored)
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Getting started

### 1. Backend (Python)

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env   # then edit .env with your keys
```

Run the API:

```bash
uvicorn api.main:app --reload --port 8000
```

Run the background sync job:

```bash
python -m scheduler.sync_job
```

### 2. Frontend (Next.js)

```bash
cd ui
npm install
npm run dev
```

The UI will be available at `http://localhost:3000` and will call the
API at the URL configured in `NEXT_PUBLIC_API_BASE_URL`.

## Tech stack

- **FastAPI** + **Uvicorn** - HTTP API
- **ChromaDB** - local persistent vector store
- **sentence-transformers** - text embeddings (default: `all-MiniLM-L6-v2`)
- **PyMuPDF**, **python-docx**, **BeautifulSoup4**, **pandas** - document parsing
- **schedule** - lightweight periodic job runner
- **Next.js** - chat-style UI

## Status

This repository currently contains the project scaffolding only.
Each module ships with docstrings and `TODO` markers describing the
behavior to be implemented next.
