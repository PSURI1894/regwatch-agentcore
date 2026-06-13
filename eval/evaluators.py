"""Accuracy metrics for the agent — the JD's 'accuracy evaluation'.

Two metrics, both grounded in the labeled dataset:
  * retrieval_recall  — did policy_rag surface the policies we expected?
  * finding_accuracy  — did the analyst correctly flag the expected policies as affected?

These are deliberately simple, deterministic functions (no LLM judge needed) so the
numbers are reproducible. See the README for adding an LLM-as-judge for citation
faithfulness on top of these.
"""

from __future__ import annotations


def retrieval_recall(result: dict, expected: list[str]) -> float:
    """Of the policies that SHOULD be retrieved, how many were?"""
    if not expected:
        return 1.0  # nothing to retrieve -> trivially satisfied
    retrieved = {p["source"] for p in result.get("candidate_policies", [])}
    hit = sum(1 for e in expected if e in retrieved)
    return hit / len(expected)


def finding_accuracy(result: dict, expected: list[str]) -> float:
    """Of the policies that SHOULD be flagged affected, how many were?

    When `expected` is empty, score 1.0 only if the agent (correctly) flagged nothing.
    """
    flagged = {
        f["policy"] for f in result.get("impact_findings", []) if f.get("affected")
    }
    if not expected:
        return 1.0 if not flagged else 0.0
    hit = sum(1 for e in expected if e in flagged)
    return hit / len(expected)
