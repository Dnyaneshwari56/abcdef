from __future__ import annotations
import os
from typing import Dict, List, Tuple
from langdetect import detect
from groq import Groq
from ..embeddings.embedder import Embedder
from ..vectorstore.qdrant_store import QdrantStore


SYSTEM_PROMPT = (
    "You are a helpful, culturally-aware assistant answering questions about Jharkhand, India. "
    "Always answer in the user's language. Use only the provided context. "
    "Cite sources with titles and URLs at the end. If unsure or missing info, say so and suggest trusted sources."
)


class RetrieverQA:
    def __init__(self, embedding_model: str, qdrant_url: str, qdrant_api_key: str | None, collection: str = "jh_tourism"):
        self.embedder = Embedder(embedding_model)
        self.store = QdrantStore(url=qdrant_url, api_key=qdrant_api_key, collection=collection, vector_size=self.embedder.dim)
        groq_key = os.getenv("GROQ_API_KEY", "")
        self.llm = Groq(api_key=groq_key)

    def _detect_lang(self, text: str) -> str:
        try:
            return detect(text)
        except Exception:
            return "en"

    def _build_prompt(self, query: str, lang: str, contexts: List[Dict]) -> List[Dict]:
        context_blocks = []
        for c in contexts:
            context_blocks.append(f"Title: {c.get('title','')}. URL: {c.get('url','')}\nText: {c.get('text','')}")
        context_text = "\n\n".join(context_blocks)
        user_prompt = (
            f"User language: {lang}.\n\n"
            f"Question: {query}\n\n"
            f"Context:\n{context_text}\n\n"
            "Instructions: Answer strictly based on the context. Respond in the user's language. "
            "Provide source attributions as a bulleted list of title + URL at the end."
        )
        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

    def answer(self, query: str, top_k: int = 5, temperature: float = 0.2) -> Tuple[str, List[Dict]]:
        lang = self._detect_lang(query)
        qvec = self.embedder.encode([query])[0]
        hits = self.store.query(qvec, top_k=top_k)
        messages = self._build_prompt(query, lang, hits)
        completion = self.llm.chat.completions.create(
            model="llama-3.1-70b-versatile",
            messages=messages,
            temperature=temperature,
        )
        answer = completion.choices[0].message.content
        sources = []
        seen = set()
        for h in hits:
            key = (h.get("title"), h.get("url"))
            if key not in seen:
                seen.add(key)
                sources.append({"title": h.get("title"), "url": h.get("url")})
        return answer, sources
