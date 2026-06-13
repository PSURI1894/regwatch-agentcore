"""AWS Bedrock AgentCore Runtime entrypoint.

`BedrockAgentCoreApp` turns this file into the HTTP server AgentCore runs in a
container (it exposes /invocations and /ping for you). Locally, `app.run()` serves
on http://localhost:8080 so you can curl it before deploying.

Deploy (after `pip install bedrock-agentcore-starter-toolkit`):
    agentcore configure --entrypoint agentcore/app.py
    agentcore launch
    agentcore invoke '{"regulation": "..."}'
"""

from __future__ import annotations

from bedrock_agentcore.runtime import BedrockAgentCoreApp

from regwatch.graph import build_graph

app = BedrockAgentCoreApp()
_graph = build_graph()  # compiled once at cold start, reused across invocations


@app.entrypoint
def invoke(payload: dict) -> dict:
    """payload: {"regulation": "<text>"}  (also accepts {"prompt": "..."})."""
    regulation = payload.get("regulation") or payload.get("prompt", "")
    if not regulation:
        return {"error": "Provide a 'regulation' field in the request payload."}

    result = _graph.invoke({"regulation": regulation})
    return {
        "report": result.get("report", ""),
        "findings": result.get("impact_findings", []),
        "ticket_id": result.get("ticket_id"),
    }


if __name__ == "__main__":
    app.run()
