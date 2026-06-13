"""The LangGraph wiring.

Flow:
    START -> supervisor -> researcher -> policy_rag -> impact_analyst -> reporter
                                                                            |
                                              (any HIGH-risk finding?) -----+
                                              yes -> ticketing -> END
                                              no  ------------------> END

The conditional edge after `reporter` is what makes this a graph and not a script:
the agent *decides* whether to take an action (file a ticket) based on its findings.
"""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from .nodes import impact_analyst, policy_rag, reporter, researcher, supervisor, ticketing
from .state import RegWatchState


def _needs_ticket(state: RegWatchState) -> str:
    findings = state.get("impact_findings", [])
    return "ticket" if any(f.get("risk") == "high" for f in findings) else "end"


def build_graph():
    g = StateGraph(RegWatchState)

    g.add_node("supervisor", supervisor.run)
    g.add_node("researcher", researcher.run)
    g.add_node("policy_rag", policy_rag.run)
    g.add_node("impact_analyst", impact_analyst.run)
    g.add_node("reporter", reporter.run)
    g.add_node("ticketing", ticketing.run)

    g.add_edge(START, "supervisor")
    g.add_edge("supervisor", "researcher")
    g.add_edge("researcher", "policy_rag")
    g.add_edge("policy_rag", "impact_analyst")
    g.add_edge("impact_analyst", "reporter")
    g.add_conditional_edges("reporter", _needs_ticket, {"ticket": "ticketing", "end": END})
    g.add_edge("ticketing", END)

    return g.compile()
