from __future__ import annotations
import hashlib
from typing import Dict, List, Tuple
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue


class QdrantStore:
    def __init__(self, url: str, api_key: str | None, collection: str, vector_size: int):
        self.client = QdrantClient(url=url, api_key=api_key)
        self.collection = collection
        self.vector_size = vector_size
        self._ensure_collection()

    def _ensure_collection(self):
        try:
            self.client.get_collection(self.collection)
        except Exception:
            self.client.recreate_collection(
                collection_name=self.collection,
                vectors_config=VectorParams(size=self.vector_size, distance=Distance.COSINE),
            )

    def _point_id(self, chunk_id: str) -> int:
        # Deterministic int ID from chunk_id
        return int(hashlib.sha256(chunk_id.encode()).hexdigest()[:16], 16)

    def upsert(self, embeddings, chunks: List[Dict]):
        points = []
        for vec, ch in zip(embeddings, chunks):
            pid = self._point_id(ch["chunk_id"])
            points.append(
                PointStruct(
                    id=pid,
                    vector=vec.tolist(),
                    payload={
                        "doc_id": ch["doc_id"],
                        "chunk_id": ch["chunk_id"],
                        "text": ch["text"],
                        "url": ch["url"],
                        "title": ch["title"],
                        "source": ch["source"],
                    },
                )
            )
        if points:
            self.client.upsert(collection_name=self.collection, points=points)

    def query(self, query_vec, top_k: int = 5, filter_by_doc: str | None = None) -> List[Dict]:
        qfilter = None
        if filter_by_doc:
            qfilter = Filter(must=[FieldCondition(key="doc_id", match=MatchValue(value=filter_by_doc))])
        results = self.client.search(
            collection_name=self.collection,
            query_vector=query_vec.tolist() if hasattr(query_vec, 'tolist') else query_vec,
            limit=top_k,
            query_filter=qfilter,
        )
        out: List[Dict] = []
        for r in results:
            payload = r.payload or {}
            payload["score"] = r.score
            out.append(payload)
        return out
