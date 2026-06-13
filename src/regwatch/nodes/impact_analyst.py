"""Impact-analyst agent: compares the regulation against each retrieved policy and
emits structured, grounded findings. This is where 'cited answers' come from —
every finding must name the source policy it relies on."""

from __future__ import annotations

from ..llm import get_llm
from ..utils import parse_json

SYSTEM = (
    "You are a compliance impact analyst. For each candidate internal policy, decide "
    "whether the new regulation affects it. Respond ONLY with a JSON array of findings. "
    "Each finding object has keys: policy (the source id), affected (boolean), "
    "risk (one of 'high','medium','low'), rationale (one sentence), and citation "
    "(the source id you grounded the claim in). Do not invent policies that were not "
    "provided."
)


def run(state: dict) -> dict:
    regulation = state["regulation"]
    policies = state.get("candidate_policies", [])

    policy_block = "\n\n".join(
        f"[{p['source']}]\n{p['text'][:1200]}" for p in policies
    ) or "(no policies retrieved)"

    llm = get_llm()
    messages = [
        {"role": "system", "content": SYSTEM},
        {
            "role": "user",
            "content": (
                f"Regulation:\n{regulation}\n\n"
                f"Context notes:\n{state.get('research_notes', '')}\n\n"
                f"Candidate policies:\n{policy_block}\n\n"
                "Return the JSON array of findings."
            ),
        },
    ]
    raw = llm.invoke(messages).content
    findings = parse_json(raw, default=[])

    # Defensive: keep only well-formed findings so downstream nodes are safe.
    valid_sources = {p["source"] for p in policies}
    clean = [
        f for f in findings
        if isinstance(f, dict) and f.get("citation") in valid_sources
    ]
    return {"impact_findings": clean}
