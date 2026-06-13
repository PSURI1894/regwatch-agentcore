"""Build the FAISS policy index. Requires Bedrock access (DRY_RUN=false).

    python scripts/ingest_policies.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from regwatch.config import settings  # noqa: E402
from regwatch.rag.ingest import build_index  # noqa: E402

if __name__ == "__main__":
    if settings.dry_run:
        raise SystemExit(
            "DRY_RUN is true, so retrieval uses keyword search and no index is needed. "
            "Set DRY_RUN=false in .env to build the real FAISS index."
        )
    build_index()
