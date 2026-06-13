"""A tiny offline stand-in for a chat model, used when DRY_RUN=true.

It is NOT smart — it sniffs the prompt for a keyword and returns canned, well-formed
output so the whole graph (and the tests) can run with no AWS calls. Replace nothing
here when you go live; just set DRY_RUN=false and the real Bedrock model is used.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class _Msg:
    """Mimics the bits of a LangChain AIMessage that our nodes read."""

    content: str


class FakeChat:
    def bind_tools(self, *_args, **_kwargs):  # so .bind_tools(...) won't blow up
        return self

    def invoke(self, messages) -> _Msg:
        prompt = _flatten(messages).lower()

        if "research plan" in prompt:
            return _Msg(
                "1. Identify the regulation's scope and effective date.\n"
                "2. Find which data/processing activities it governs.\n"
                "3. Note any new obligations or penalties."
            )

        if "json" in prompt and "finding" in prompt:
            # Canned impact findings keyed off whatever policies were passed in.
            return _Msg(
                '[{"policy": "data-retention-policy", "affected": true, '
                '"risk": "high", "rationale": "Retention window exceeds the new '
                'limit.", "citation": "data-retention-policy"}]'
            )

        # Default: a generic synthesis paragraph.
        return _Msg(
            "Summary: the regulation introduces stricter requirements that likely "
            "affect existing internal policies; see findings for specifics."
        )


def _flatten(messages) -> str:
    if isinstance(messages, str):
        return messages
    parts = []
    for m in messages:
        parts.append(getattr(m, "content", None) or (m.get("content", "") if isinstance(m, dict) else str(m)))
    return "\n".join(str(p) for p in parts)
