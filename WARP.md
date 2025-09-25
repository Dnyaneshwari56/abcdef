# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

Project overview

A multilingual RAG chatbot for Jharkhand tourism. The end-to-end flow is:
- Scrape trusted sources with Selenium (headless Chrome)
- Clean and chunk page text (~500 tokens with 50-token overlap)
- Embed chunks with a multilingual Sentence-Transformers model
- Upsert embeddings + metadata into a Qdrant collection (jh_tourism)
- Retrieve top-K chunks by cosine similarity
- Prompt a Groq LLM to answer strictly from retrieved context, responding in the user’s language with citations
- Streamlit app provides the UI

Common commands (PowerShell on Windows)

Environment and dependencies

- Create and activate a virtualenv, then install dependencies:
  - python -m venv .venv
  - .\.venv\Scripts\Activate.ps1
  - pip install -r requirements.txt

- Configure environment variables (create a .env file in the repo root or set per-shell session). Required keys:
  - GROQ_API_KEY
  - QDRANT_URL (e.g., http://localhost:6333)
  - QDRANT_API_KEY (only for Qdrant Cloud)
  - EMBEDDING_MODEL (defaults to sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2)
  - SCRAPE_START_URLS (comma-separated list; falls back to defaults if not set)

Vector database (Qdrant)

- Start local Qdrant via Docker Desktop:
  - docker compose up -d
- Stop/cleanup when needed:
  - docker compose down
- Verify service:
  - curl http://localhost:6333/collections

Ingestion and indexing

- Run the full scrape → chunk → embed → upsert pipeline:
  - python -m scripts.ingest_and_index
- Override seed URLs for a single run (example):
  - $env:SCRAPE_START_URLS = 'https://www.jharkhandtourism.gov.in/,https://en.wikipedia.org/wiki/Jharkhand'
  - python -m scripts.ingest_and_index

Application (Streamlit)

- Start the UI:
  - streamlit run streamlit_app.py

What to know about architecture

Configuration
- src/config.py loads Settings from environment (.env supported via python-dotenv). Defaults:
  - QDRANT_URL → http://localhost:6333
  - EMBEDDING_MODEL → sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
  - SCRAPE_START_URLS → a small default set if not configured
- Collection name is hardcoded as jh_tourism in both the ingestion script and the app; change consistently in scripts/ingest_and_index.py and streamlit_app.py (RetrieverQA init) if you rename it.

Scraping and preprocessing
- src/scrape/selenium_scraper.py
  - make_driver() configures headless Chrome via webdriver-manager (Chrome must be installed).
  - scrape_urls() visits each URL, attempts simple cookie consent clicks, captures HTML, extracts readable text with BeautifulSoup (h1–h4, p, li) while removing boilerplate tags (script/style/nav/etc.).
  - Outputs a list of Document objects (src/types.py) with deterministic IDs.
- src/process/chunking.py
  - build_tokenizer() uses the Hugging Face tokenizer corresponding to the embedding model.
  - chunk_text() tokenizes and slices text into ~500-token windows with 50-token overlap.
  - documents_to_chunks() produces chunk records with metadata (doc_id, chunk_id, url, title, source, text).

Embeddings
- src/embeddings/embedder.py wraps SentenceTransformer; encodes with normalization and exposes embedding dimension via self.dim. The tokenizer used for chunking should match the embedding model for consistent token budgeting.

Vector store (Qdrant)
- src/vectorstore/qdrant_store.py
  - Ensures the collection exists (COSINE distance; size taken from the embedding model dimension).
  - Upserts points with payload fields: doc_id, chunk_id, text, url, title, source. point.id is a deterministic int from chunk_id.
  - query() searches with an optional filter by doc_id; returns payload + score.

Retrieval + generation
- src/retrieval/retriever.py
  - RetrieverQA wires Embedder and QdrantStore.
  - Language is auto-detected (langdetect) to instruct the LLM to respond in the user’s language.
  - SYSTEM_PROMPT constrains answers to provided context and requests source attributions.
  - Groq chat.completions is called with model "llama-3.1-70b-versatile" and configurable temperature.
  - answer() returns (answer_text, sources[]) where sources de-duplicate by (title, url).

Application UI
- streamlit_app.py
  - Caches a RetrieverQA instance using environment-backed settings.
  - Sidebar exposes top_k and temperature; main panel takes multiline queries and renders answers + source links.

Data and artifacts
- scripts/ingest_and_index.py writes artifacts for inspection:
  - data/raw/documents.jsonl (scraped Documents)
  - data/processed/chunks.jsonl (final chunk records)

Notes and caveats
- Chrome: webdriver-manager installs/locates a matching ChromeDriver at runtime; ensure Chrome is available on the machine.
- Qdrant collection management: _ensure_collection() creates the collection if missing; it does not drop existing data unless the collection is recreated manually elsewhere.
- Secrets: provide GROQ_API_KEY via environment; do not commit .env files.

Key files
- scripts/ingest_and_index.py — end-to-end pipeline
- streamlit_app.py — user interface
- src/… — core modules for config, scraping, chunking, embeddings, vector store, retrieval
- docker-compose.yml — local Qdrant service

Pulled highlights from README.md
- Prereqs: Python 3.9+, Docker (for local Qdrant), Groq API key
- Quickstart aligns with the commands above (venv, pip install, docker compose up, python -m scripts.ingest_and_index, streamlit run streamlit_app.py)

There are no CLAUDE, Cursor, or Copilot rule files present in this repository at the time of writing.
