"""LLM factory. One place that decides which chat model every node uses.

Default provider is Google Gemini (free API key, no credit card). Switch providers by
changing LLM_PROVIDER in .env — no node code changes. DRY_RUN short-circuits to an
offline fake so the graph runs with no network at all.
"""

from __future__ import annotations

from functools import lru_cache

from .config import settings


@lru_cache(maxsize=4)
def get_llm(temperature: float = 0.0):
    """Return a chat model. Cached so we don't rebuild a client per node call."""
    if settings.dry_run:
        from .fake_llm import FakeChat

        return FakeChat()

    provider = settings.llm_provider.lower()

    if provider == "gemini":  # FREE
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            google_api_key=settings.google_api_key,
            temperature=temperature,
            max_output_tokens=settings.max_tokens,
        )

    if provider == "groq":  # FREE
        from langchain_groq import ChatGroq

        return ChatGroq(
            model=settings.groq_model,
            api_key=settings.groq_api_key,
            temperature=temperature,
            max_tokens=settings.max_tokens,
        )

    if provider == "ollama":  # FREE, fully local
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=temperature,
        )

    if provider == "bedrock":  # NOT free (AWS)
        from langchain_aws import ChatBedrockConverse

        return ChatBedrockConverse(
            model=settings.bedrock_model_id,
            region_name=settings.aws_region,
            temperature=temperature,
            max_tokens=settings.max_tokens,
        )

    raise ValueError(
        f"Unknown LLM_PROVIDER {settings.llm_provider!r}. "
        "Use one of: gemini, groq, ollama, bedrock."
    )
