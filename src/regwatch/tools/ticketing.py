"""Mock enterprise ticketing tool (stand-in for ServiceNow / Jira).

Demonstrates an agent taking an *action* in an external system, not just answering.
It writes a JSON ticket to data/tickets/ and returns the id. Swap the body for a real
REST call when you have an endpoint.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from ..config import settings


def create_ticket(title: str, body: str, priority: str = "high") -> str:
    ticket_id = f"REG-{uuid.uuid4().hex[:8].upper()}"
    out_dir = Path(settings.tickets_path)
    out_dir.mkdir(parents=True, exist_ok=True)

    payload = {
        "id": ticket_id,
        "title": title,
        "body": body,
        "priority": priority,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    (out_dir / f"{ticket_id}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return ticket_id
