"""Central settings, loaded from environment / .env via pydantic-settings.

One `settings` object is imported everywhere else, so there is a single source of
truth for the LLM provider, model ids, and the DRY_RUN switch.
"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Offline mode: no API calls at all (fake LLM + keyword retriever).
    dry_run: bool = True

    # Which chat model to use when not in DRY_RUN: gemini | groq | ollama | bedrock
    llm_provider: str = "gemini"
    # Which embedding model for RAG: gemini | huggingface | bedrock
    embed_provider: str = "gemini"
    max_tokens: int = 2048

    # --- Google Gemini (FREE tier: https://aistudio.google.com/apikey) ---------
    google_api_key: str | None = None
    gemini_model: str = "gemini-2.0-flash"
    gemini_embed_model: str = "models/text-embedding-004"

    # --- Groq (FREE tier: https://console.groq.com) — hosts Llama models -------
    groq_api_key: str | None = None
    groq_model: str = "llama-3.3-70b-versatile"

    # --- Ollama (fully local, no key — https://ollama.com) ---------------------
    ollama_model: str = "llama3.1"
    ollama_base_url: str = "http://localhost:11434"

    # --- AWS Bedrock (optional, NOT free; keeps the AgentCore path working) -----
    aws_region: str = "us-east-1"
    bedrock_model_id: str = "us.anthropic.claude-3-5-sonnet-20241022-v2:0"
    bedrock_embed_model_id: str = "amazon.titan-embed-text-v2:0"

    # Local FAISS index location (relative to repo root).
    vector_store_path: str = "data/index"
    policies_path: str = "data/policies"
    tickets_path: str = "data/tickets"

    # Optional integrations
    tavily_api_key: str | None = None
    langsmith_api_key: str | None = None
    langsmith_project: str = "regwatch-agentcore"


settings = Settings()
