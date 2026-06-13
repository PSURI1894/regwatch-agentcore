"""Policy-RAG agent: retrieves the internal policies most relevant to the
regulation (the 'retrieval' half of RAG). No LLM call here — just retrieval."""

from __future__ import annotations

from ..rag.retriever import retrieve_policies


def run(state: dict) -> dict:
    # Query with the regulation plus any research notes for richer recall.
    query = state["regulation"]
    if state.get("research_notes"):
        query = f"{query}\n{state['research_notes']}"

    policies = retrieve_policies(query, k=4)
    return {"candidate_policies": policies}
