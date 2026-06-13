"""Small shared helpers."""

from __future__ import annotations

import json
import re
from typing import Any


def parse_json(text: str, default: Any = None) -> Any:
    """Best-effort extraction of a JSON object/array from an LLM response.

    Models sometimes wrap JSON in prose or ```json fences; this grabs the first
    balanced {...} or [...] block and parses it. Returns `default` on failure
    instead of raising, so a single bad response can't crash the graph.
    """
    if not text:
        return default
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
    candidate = fenced.group(1) if fenced else text
    match = re.search(r"(\{.*\}|\[.*\])", candidate, re.DOTALL)
    if not match:
        return default
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError:
        return default
