"""Run the whole graph locally without AgentCore — the fastest dev loop.

    python scripts/run_local.py
    python scripts/run_local.py "Your own regulation text here"
"""

from __future__ import annotations

import sys
from pathlib import Path

# Make `regwatch` importable when running from a checkout without `pip install -e .`.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from regwatch.graph import build_graph  # noqa: E402

SAMPLE = (
    "New data protection rule: personal data of EU residents may be retained for no "
    "longer than 12 months after the account is closed, after which it must be deleted. "
    "Data subjects gain the right to request deletion within 30 days."
)


def main() -> None:
    regulation = sys.argv[1] if len(sys.argv) > 1 else SAMPLE
    graph = build_graph()
    result = graph.invoke({"regulation": regulation})

    print(result["report"])
    if result.get("ticket_id"):
        print(f"\n>> Filed ticket: {result['ticket_id']}")


if __name__ == "__main__":
    main()
