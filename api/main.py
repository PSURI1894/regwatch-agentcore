"""FastAPI service exposing the RegWatch agent over HTTP.

Endpoints:
  GET  /         -> tiny demo page (paste a regulation, see the report)
  POST /analyze  -> JSON in/out:  {"regulation": "..."} -> {report, findings, ticket_id}
  GET  /health   -> liveness + which provider/mode is active

Run locally:   uvicorn api.main:app --reload
Render runs:   uvicorn api.main:app --host 0.0.0.0 --port $PORT
"""

from __future__ import annotations

import sys
from contextlib import asynccontextmanager
from pathlib import Path

# Make `regwatch` importable even without `pip install -e .` (belt and suspenders).
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fastapi import FastAPI  # noqa: E402
from fastapi.responses import HTMLResponse  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from regwatch.config import settings  # noqa: E402
from regwatch.graph import build_graph  # noqa: E402

_graph = None


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global _graph
    # When live (not DRY_RUN), build the FAISS policy index on first boot if missing.
    if not settings.dry_run and not Path(settings.vector_store_path).exists():
        try:
            from regwatch.rag.ingest import build_index

            build_index()
        except Exception as exc:  # don't let a bad key crash the whole service
            print(f"[startup] policy index not built ({exc}); set GOOGLE_API_KEY?")
    _graph = build_graph()
    yield


app = FastAPI(title="RegWatch — Regulatory Change Impact Agent", lifespan=lifespan)


class AnalyzeIn(BaseModel):
    regulation: str


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "mode": "DRY_RUN (offline fake)" if settings.dry_run else f"live:{settings.llm_provider}",
    }


@app.post("/analyze")
def analyze(body: AnalyzeIn) -> dict:
    result = _graph.invoke({"regulation": body.regulation})
    return {
        "report": result.get("report", ""),
        "findings": result.get("impact_findings", []),
        "ticket_id": result.get("ticket_id"),
    }


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    mode = "DRY_RUN (offline fake)" if settings.dry_run else f"live · {settings.llm_provider}"
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>RegWatch</title>
<style>
 body{{font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;color:#1a1a1a}}
 textarea{{width:100%;height:120px;font:inherit;padding:.6rem;box-sizing:border-box}}
 button{{margin-top:.6rem;padding:.5rem 1.1rem;font:inherit;cursor:pointer}}
 pre{{white-space:pre-wrap;background:#f6f6f6;padding:1rem;border-radius:8px;overflow:auto}}
 .mode{{font-size:.85rem;color:#666}}
</style></head><body>
 <h1>RegWatch</h1>
 <p>Paste a new or changed regulation. The agent maps it onto internal policies and
    returns a cited impact report.</p>
 <p class="mode">mode: {mode}</p>
 <textarea id="reg" placeholder="e.g. Personal data must be deleted within 12 months of account closure..."></textarea><br>
 <button onclick="run()">Analyze</button>
 <pre id="out"></pre>
 <script>
  async function run() {{
    const out = document.getElementById('out');
    out.textContent = 'Analyzing...';
    const r = await fetch('/analyze', {{
      method:'POST', headers:{{'Content-Type':'application/json'}},
      body: JSON.stringify({{regulation: document.getElementById('reg').value}})
    }});
    const data = await r.json();
    out.textContent = data.report + (data.ticket_id ? '\\n\\n>> Filed ticket: '+data.ticket_id : '');
  }}
 </script>
</body></html>"""
