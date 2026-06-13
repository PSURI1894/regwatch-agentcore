"""Embedding factory for the RAG index — kept separate from the chat LLM so you can
mix providers (e.g. Groq chat + free local HuggingFace embeddings).

Default is Gemini embeddings (free, same key as the chat model)."""

from __future__ import annotations

from functools import lru_cache

from .config import settings


@lru_cache(maxsize=2)
def get_embeddings():
    provider = settings.embed_provider.lower()

    if provider == "gemini":  # FREE
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        return GoogleGenerativeAIEmbeddings(
            model=settings.gemini_embed_model,
            google_api_key=settings.google_api_key,
        )

    if provider == "huggingface":  # FREE, runs locally (downloads a small model once)
        from langchain_huggingface import HuggingFaceEmbeddings

        return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    if provider == "bedrock":  # NOT free (AWS)
        from langchain_aws import BedrockEmbeddings

        return BedrockEmbeddings(
            model_id=settings.bedrock_embed_model_id,
            region_name=settings.aws_region,
        )

    raise ValueError(
        f"Unknown EMBED_PROVIDER {settings.embed_provider!r}. "
        "Use one of: gemini, huggingface, bedrock."
    )
