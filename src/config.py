import os
from dataclasses import dataclass
from typing import List
from dotenv import load_dotenv

load_dotenv()

DEFAULT_URLS = [
    "https://www.jharkhandtourism.gov.in/",
    "https://en.wikipedia.org/wiki/Jharkhand",
]

@dataclass
class Settings:
    groq_api_key: str
    qdrant_url: str
    qdrant_api_key: str | None
    embedding_model: str
    scrape_start_urls: List[str]


def get_settings() -> Settings:
    groq_api_key = os.getenv("GROQ_API_KEY", "")
    qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")
    embedding_model = os.getenv(
        "EMBEDDING_MODEL",
        "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    )
    urls_env = os.getenv("SCRAPE_START_URLS", "")
    start_urls = [u.strip() for u in urls_env.split(",") if u.strip()] or DEFAULT_URLS

    return Settings(
        groq_api_key=groq_api_key,
        qdrant_url=qdrant_url,
        qdrant_api_key=qdrant_api_key,
        embedding_model=embedding_model,
        scrape_start_urls=start_urls,
    )
