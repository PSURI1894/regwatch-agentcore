"""Researcher agent: gathers external context with the web_search tool, then
summarizes it against the supervisor's plan."""

from __future__ import annotations

from ..llm import get_llm
from ..tools.web_search import web_search

SYSTEM = (
    "You are a research assistant. Using the regulation, the research plan, and the "
    "raw search results provided, write 3-5 concise bullet points of factual context "
    "relevant to assessing policy impact. Do not speculate beyond the sources."
)


def run(state: dict) -> dict:
    regulation = state["regulation"]
    plan = state.get("research_plan", "")

    # The 'tool call'. (See README to make the LLM choose tools itself via ReAct.)
    raw = web_search(query=regulation[:200])

    llm = get_llm()
    messages = [
        {"role": "system", "content": SYSTEM},
        {
            "role": "user",
            "content": (
                f"Regulation:\n{regulation}\n\nResearch plan:\n{plan}\n\n"
                f"Search results:\n{raw}\n\nWrite the context bullets."
            ),
        },
    ]
    notes = llm.invoke(messages).content
    return {"research_notes": notes}
