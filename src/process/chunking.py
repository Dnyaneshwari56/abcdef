from __future__ import annotations
from typing import Dict, List
from transformers import AutoTokenizer
from ..types import Document


def build_tokenizer(model_name: str):
    return AutoTokenizer.from_pretrained(model_name)


def chunk_text(text: str, tokenizer, max_tokens: int = 500, overlap: int = 50) -> List[str]:
    tokens = tokenizer(text, add_special_tokens=False)["input_ids"]
    chunks = []
    start = 0
    while start < len(tokens):
        end = min(start + max_tokens, len(tokens))
        chunk_ids = tokens[start:end]
        chunk_text = tokenizer.decode(chunk_ids, skip_special_tokens=True)
        chunks.append(chunk_text.strip())
        if end == len(tokens):
            break
        start = end - overlap
        if start < 0:
            start = 0
    return [c for c in chunks if c]


def documents_to_chunks(docs: List[Document], tokenizer, max_tokens: int = 500, overlap: int = 50) -> List[Dict]:
    chunk_records: List[Dict] = []
    for d in docs:
        parts = chunk_text(d.text, tokenizer, max_tokens=max_tokens, overlap=overlap)
        for idx, part in enumerate(parts):
            chunk_records.append(
                {
                    "doc_id": d.id,
                    "chunk_id": f"{d.id}-{idx}",
                    "text": part,
                    "url": d.url,
                    "title": d.title,
                    "source": d.source,
                }
            )
    return chunk_records
