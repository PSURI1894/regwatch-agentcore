"""Build the policy vector index: chunk -> embed -> FAISS.

This is the "RAG pipeline component" the JD calls out (chunking, embedding,
retrieval). Run it once after you enable Bedrock:  python scripts/ingest_policies.py
"""

from __future__ import annotations

from pathlib import Path

from ..config import settings


def load_policy_docs(policies_dir: str | Path):
    """Read every markdown policy file into a LangChain Document with its source id."""
    from langchain_core.documents import Document

    docs = []
    for path in sorted(Path(policies_dir).glob("*.md")):
        docs.append(
            Document(
                page_content=path.read_text(encoding="utf-8"),
                metadata={"source": path.stem},  # e.g. "data-retention-policy"
            )
        )
    return docs


def build_index() -> str:
    """Chunk + embed all policies and persist a FAISS index. Returns the path."""
    from langchain_community.vectorstores import FAISS
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    from ..embeddings import get_embeddings

    docs = load_policy_docs(settings.policies_path)
    if not docs:
        raise SystemExit(f"No .md policies found in {settings.policies_path!r}")

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
    chunks = splitter.split_documents(docs)

    store = FAISS.from_documents(chunks, get_embeddings())
    store.save_local(settings.vector_store_path)

    print(f"Indexed {len(chunks)} chunks from {len(docs)} policies "
          f"-> {settings.vector_store_path}")
    return settings.vector_store_path


if __name__ == "__main__":
    build_index()
