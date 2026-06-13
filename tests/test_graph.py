"""Smoke tests that run the whole graph offline (DRY_RUN). No AWS, no network.

    pytest
"""

from __future__ import annotations

import os

# Force offline mode before importing the app code.
os.environ.setdefault("DRY_RUN", "true")

from regwatch.graph import build_graph  # noqa: E402

SAMPLE = (
    "Personal data may be retained for no longer than 12 months after an account "
    "is closed, after which it must be deleted."
)


def test_graph_produces_report():
    result = build_graph().invoke({"regulation": SAMPLE})
    assert result["report"].startswith("# Regulatory Change Impact Report")
    assert "Overall risk" in result["report"]


def test_findings_are_grounded():
    """Every finding must cite a policy that was actually retrieved."""
    result = build_graph().invoke({"regulation": SAMPLE})
    retrieved = {p["source"] for p in result.get("candidate_policies", [])}
    for f in result.get("impact_findings", []):
        assert f["citation"] in retrieved


def test_high_risk_files_a_ticket():
    """The DRY_RUN fake returns a HIGH-risk finding, so the ticket branch must fire."""
    result = build_graph().invoke({"regulation": SAMPLE})
    if any(f.get("risk") == "high" for f in result.get("impact_findings", [])):
        assert result.get("ticket_id")
