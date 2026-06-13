"""The graph's shared state.

In LangGraph, every node receives this dict and returns a partial dict that gets
merged in. Keeping the shape in one place makes the data flow between agents obvious.
"""

from __future__ import annotations

from typing import TypedDict


class Finding(TypedDict):
    policy: str          # which internal policy is implicated
    affected: bool       # does the regulation actually touch it?
    risk: str            # "high" | "medium" | "low"
    rationale: str       # one-line why
    citation: str        # source id the claim is grounded in


class RegWatchState(TypedDict, total=False):
    # --- input ---
    regulation: str               # the new/changed regulation text or summary

    # --- intermediate (filled by nodes) ---
    research_plan: str            # supervisor: what to investigate
    research_notes: str           # researcher: external context gathered via tools
    candidate_policies: list      # policy_rag: retrieved internal-policy chunks
    impact_findings: list[Finding]  # impact_analyst: structured per-policy verdicts

    # --- output ---
    report: str                   # reporter: final cited markdown report
    ticket_id: str | None         # ticketing: id if a high-risk ticket was filed
