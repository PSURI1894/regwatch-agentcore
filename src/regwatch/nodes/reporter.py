"""Reporter agent: composes the final cited markdown report from the findings.

Kept template-driven (not an LLM call) so the report is deterministic and always
cites its sources — the LLM already did the reasoning in the analyst node.
"""

from __future__ import annotations

_RISK_ORDER = {"high": 0, "medium": 1, "low": 2}


def run(state: dict) -> dict:
    regulation = state["regulation"]
    findings = sorted(
        state.get("impact_findings", []),
        key=lambda f: _RISK_ORDER.get(f.get("risk", "low"), 3),
    )

    overall = "high" if any(f.get("risk") == "high" for f in findings) else (
        "medium" if any(f.get("risk") == "medium" for f in findings) else "low"
    )

    lines = [
        "# Regulatory Change Impact Report",
        "",
        f"**Overall risk:** {overall.upper()}",
        "",
        "## Regulation",
        regulation.strip(),
        "",
        "## Affected policies",
        "",
        "| Policy | Affected | Risk | Rationale | Source |",
        "| --- | --- | --- | --- | --- |",
    ]
    if findings:
        for f in findings:
            lines.append(
                f"| {f.get('policy','?')} | {'Yes' if f.get('affected') else 'No'} "
                f"| {f.get('risk','?')} | {f.get('rationale','')} "
                f"| `{f.get('citation','?')}` |"
            )
    else:
        lines.append("| _none_ | – | – | No relevant internal policies found. | – |")

    return {"report": "\n".join(lines)}
