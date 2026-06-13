"""Supervisor agent: turns the raw regulation into a short research plan.

This is the 'planning' step that makes the system agentic rather than a fixed
pipeline — the plan it produces steers what the researcher looks for.
"""

from __future__ import annotations

from ..llm import get_llm

SYSTEM = (
    "You are a compliance analyst. Given a new or changed regulation, write a short "
    "research plan (max 3 numbered steps) describing what to investigate to assess "
    "its impact on a company's internal policies. Output only the numbered list."
)


def run(state: dict) -> dict:
    regulation = state["regulation"]
    llm = get_llm()
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Regulation:\n{regulation}\n\nWrite the research plan."},
    ]
    plan = llm.invoke(messages).content
    return {"research_plan": plan}
