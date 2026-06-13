"""Retrieve the internal policies most relevant to a regulation.

Two paths:
  * DRY_RUN  -> naive keyword-overlap search over the raw markdown (no AWS).
  * live     -> semantic search over the FAISS index built by ingest.py.
Both return the same shape, so the rest of the graph doesn't care which ran.
"""

from __future__ import annotations

import re
from pathlib import Path

from ..config import settings


def retrieve_policies(query: str, k: int = 4) -> list[dict]:
    if settings.dry_run:
        return _keyword_retrieve(query, k)
    return _semantic_retrieve(query, k)


def _semantic_retrieve(query: str, k: int) -> list[dict]:
    from langchain_community.vectorstores import FAISS

    from ..embeddings import get_embeddings

    store = FAISS.load_local(
        settings.vector_store_path,
        get_embeddings(),
        allow_dangerous_deserialization=True,  # it's our own local index
    )
    hits = store.similarity_search(query, k=k)
    return [{"source": d.metadata.get("source", "?"), "text": d.page_content} for d in hits]


def _keyword_retrieve(query: str, k: int) -> list[dict]:
    """Score each policy file by how many query words it contains. Good enough offline."""
    terms = set(_tokenize(query))
    scored = []
    for path in sorted(Path(settings.policies_path).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        overlap = len(terms & set(_tokenize(text)))
        if overlap:
            scored.append((overlap, {"source": path.stem, "text": text}))
    scored.sort(key=lambda s: s[0], reverse=True)
    return [doc for _, doc in scored[:k]]


def _tokenize(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z]{4,}", text.lower())]
