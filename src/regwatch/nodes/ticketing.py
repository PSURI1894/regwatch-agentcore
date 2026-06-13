"""Ticketing agent: only reached when the report flags HIGH risk. Files a ticket in
the mock enterprise system so a human reviews it — the agent's 'action' step."""

from __future__ import annotations

from ..tools.ticketing import create_ticket


def run(state: dict) -> dict:
    high = [f for f in state.get("impact_findings", []) if f.get("risk") == "high"]
    title = f"High-risk regulatory impact: {len(high)} policy(ies) need review"
    ticket_id = create_ticket(title=title, body=state.get("report", ""), priority="high")
    return {"ticket_id": ticket_id}
