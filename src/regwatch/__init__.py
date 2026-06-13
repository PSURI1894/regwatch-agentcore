"""Regulatory Change Impact Agent — a LangGraph multi-agent on Bedrock AgentCore."""

__all__ = ["build_graph"]


def build_graph(*args, **kwargs):
    # Lazy import so `import regwatch` is cheap and side-effect free.
    from .graph import build_graph as _build

    return _build(*args, **kwargs)
