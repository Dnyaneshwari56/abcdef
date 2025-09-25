# Jharkhand Tourism Multilingual Chatbot

A multilingual RAG chatbot for Jharkhand tourism that:
- Scrapes trusted sources with Selenium
- Cleans and chunks documents (~500 tokens with overlap)
- Creates embeddings using a multilingual Sentence-Transformers model
- Stores vectors and metadata in Qdrant
- Retrieves relevant chunks with semantic search
- Generates culturally rich, source-attributed answers via Groq models
- Responds in the user's language
- Provides a Streamlit UI

## Stack
- Python, Streamlit
- Selenium + webdriver-manager, BeautifulSoup (lxml)
- Sentence-Transformers (multilingual)
- Qdrant (vector DB)
- Groq (LLM inference)

## Quickstart

1) Prerequisites
- Python 3.9+
- Docker (for local Qdrant) or a Qdrant Cloud URL/API key
- A Groq API Key

2) Setup
```powershell
# From project root
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3) Configure environment
Copy .env.example to .env and fill in values (do not commit secrets):
- GROQ_API_KEY
- QDRANT_URL (e.g., http://localhost:6333)
- QDRANT_API_KEY (if using Qdrant Cloud)
- EMBEDDING_MODEL (default is multilingual)
- SCRAPE_START_URLS (comma-separated list of seed URLs)

4) Launch Qdrant (local)
```powershell
# Requires Docker Desktop
docker compose up -d
```
Qdrant will be available at http://localhost:6333.

5) Ingest and index data
```powershell
# Still in the venv
python -m scripts.ingest_and_index
```
This will:
- Scrape trusted sources
- Clean and chunk text (~500 tokens, with overlap)
- Embed chunks and upsert to Qdrant with metadata

6) Run the Streamlit app
```powershell
streamlit run streamlit_app.py
```
Open the provided URL and ask questions in any language. The chatbot will respond in your language and include source attributions.

## Notes
- The default embedding model is multilingual: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
- Ensure you follow robots.txt and site terms for scraping.
- If using Qdrant Cloud, set QDRANT_URL and QDRANT_API_KEY appropriately.
- To modify seed URLs, edit SCRAPE_START_URLS in .env.
