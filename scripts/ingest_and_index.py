from __future__ import annotations
import json
from pathlib import Path
from typing import List
from tqdm import tqdm
from src.config import get_settings
from src.scrape.selenium_scraper import scrape_urls
from src.process.chunking import build_tokenizer, documents_to_chunks
from src.embeddings.embedder import Embedder
from src.vectorstore.qdrant_store import QdrantStore


def main():
    settings = get_settings()

    data_raw = Path("data/raw")
    data_processed = Path("data/processed")
    data_raw.mkdir(parents=True, exist_ok=True)
    data_processed.mkdir(parents=True, exist_ok=True)

    # 1) Scrape
    print("Scraping seed URLs...")
    docs = scrape_urls(settings.scrape_start_urls)
    raw_path = data_raw / "documents.jsonl"
    with raw_path.open("w", encoding="utf-8") as f:
        for d in docs:
            f.write(json.dumps(d.__dict__, ensure_ascii=False) + "\n")
    print(f"Saved {len(docs)} documents -> {raw_path}")

    if not docs:
        print("No documents scraped. Check your URLs or network.")
        return

    # 2) Chunk
    print("Chunking documents (~500 tokens with overlap)...")
    tok = build_tokenizer(settings.embedding_model)
    chunks = documents_to_chunks(docs, tokenizer=tok, max_tokens=500, overlap=50)
    chunks_path = data_processed / "chunks.jsonl"
    with chunks_path.open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(f"Saved {len(chunks)} chunks -> {chunks_path}")

    # 3) Embed
    print("Creating embeddings...")
    embedder = Embedder(settings.embedding_model)
    embeddings = embedder.encode([c["text"] for c in tqdm(chunks)])

    # 4) Index in Qdrant
    print("Upserting into Qdrant...")
    store = QdrantStore(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key,
        collection="jh_tourism",
        vector_size=embedder.dim,
    )
    store.upsert(embeddings, chunks)
    print("Done.")


if __name__ == "__main__":
    main()
