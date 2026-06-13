# RegWatch — Regulatory Change Impact Agent

A **LangGraph multi-agent system** that reads a new or changed regulation, figures out
**which of a company's internal policies it affects**, writes a **cited impact report**,
and **files a ticket** when the risk is high. It is **provider-agnostic** — runs for free
on **Google Gemini** (default), **Groq**, or local **Ollama**, and is **AgentCore-ready**
for deployment on **AWS Bedrock** when you want it.

> Built to mirror the Thomson Reuters CoE stack: LangGraph + LangChain + AWS AgentCore,
> RAG (chunk → embed → retrieve), accuracy evaluation, and an agent connected to a
> (mock) enterprise system.

---

## Why this exists / what it demonstrates

| Skill the role wants | Where it lives here |
| --- | --- |
| Agentic design (LangGraph) | [`graph.py`](src/regwatch/graph.py) — 6 nodes + a conditional action edge |
| RAG pipeline (chunk/embed/retrieve) | [`rag/ingest.py`](src/regwatch/rag/ingest.py), [`rag/retriever.py`](src/regwatch/rag/retriever.py) |
| Accuracy evaluation | [`eval/`](eval/) — labeled dataset + recall & finding-accuracy metrics |
| Connected to enterprise systems | [`tools/ticketing.py`](src/regwatch/tools/ticketing.py) (mock ServiceNow/Jira), [`tools/web_search.py`](src/regwatch/tools/web_search.py) |
| Pluggable cloud models (Gemini/Groq/Bedrock) | [`llm.py`](src/regwatch/llm.py), [`embeddings.py`](src/regwatch/embeddings.py) |
| FastAPI service + free Render deploy | [`api/main.py`](api/main.py), [`render.yaml`](render.yaml) |
| AWS AgentCore-ready deploy | [`agentcore/app.py`](agentcore/app.py) |
| Clean, testable Python | [`tests/`](tests/) — full graph runs offline |

## Architecture

```
   regulation text
        │
        ▼
  ┌────────────┐   plans what to research
  │ supervisor │
  └─────┬──────┘
        ▼
  ┌────────────┐   web_search tool (Tavily or mock)
  │ researcher │
  └─────┬──────┘
        ▼
  ┌────────────┐   retrieves internal policies (FAISS / keyword)
  │ policy_rag │
  └─────┬──────┘
        ▼
  ┌──────────────┐  LLM compares reg ↔ policies, emits cited findings
  │ impact_analyst│
  └─────┬────────┘
        ▼
  ┌────────────┐   builds the cited markdown report
  │  reporter  │
  └─────┬──────┘
        │  any HIGH-risk finding?
   ┌────┴─────┐
   ▼          ▼
 ticketing   END
 (files a
  ticket)
```

## Quickstart (offline — no AWS, no cost)

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .            # makes `regwatch` importable

copy .env.example .env      # DRY_RUN=true by default

python scripts/run_local.py   # prints a full cited report
pytest                        # runs the graph end-to-end offline
python eval/run_eval.py       # prints accuracy metrics
```

`DRY_RUN=true` swaps in a fake LLM + a keyword retriever, so the **entire graph runs with
zero AWS calls**. Use it to understand and test every node before spending a cent.

## Going live for FREE (recommended)

Default provider is **Google Gemini** — a free API key, no credit card:

1. Get a key at <https://aistudio.google.com/apikey>.
2. `pip install langchain-google-genai`
3. Edit `.env`: set `DRY_RUN=false` and paste the key into `GOOGLE_API_KEY`.
4. Build the policy index (uses free Gemini embeddings), then run:
   ```bash
   python scripts/ingest_policies.py
   python scripts/run_local.py
   ```

**Other free options** (just change `.env`, no code edits):

| Provider | `LLM_PROVIDER` | Get a key / setup |
| --- | --- | --- |
| Gemini (default) | `gemini` | free, no card — aistudio.google.com |
| Groq (Llama) | `groq` | free — console.groq.com (`pip install langchain-groq`) |
| Ollama (local) | `ollama` | free, offline — install Ollama, `ollama pull llama3.1` |
| AWS Bedrock | `bedrock` | paid — needs AWS account (`pip install langchain-aws`) |

> No Anthropic API key is used anywhere. Bedrock (if you ever choose it) bills through AWS.

## Deploy to Render (free)

A FastAPI service ([`api/main.py`](api/main.py)) exposes the agent as a web app:
`GET /` (demo page), `POST /analyze` (JSON), `GET /health`. The [`render.yaml`](render.yaml)
blueprint deploys it to Render's free tier.

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/PSURI1894/regwatch-agentcore)

1. Get a free Gemini key: <https://aistudio.google.com/apikey>
2. On <https://dashboard.render.com> → **New → Blueprint** → connect this repo.
3. Render reads `render.yaml` and prompts for **`GOOGLE_API_KEY`** — paste your key.
4. Deploy. Your app is live at `https://regwatch.onrender.com` (or similar).

> No key yet? Set `DRY_RUN=true` in `render.yaml` for a zero-key deploy that serves the
> offline fake. Free instances sleep after ~15 min idle, so the first request is slow.

Run the same server locally:
```bash
uvicorn api.main:app --reload   # http://127.0.0.1:8000
```

## Deploy to AWS Bedrock AgentCore (optional, paid)

You keep developing and running for free on Gemini/Groq locally. AgentCore is the
*enterprise deployment story* — the code is ready for it, but hosting on AgentCore needs
an AWS account. (For a free live demo instead, host [`agentcore/app.py`](agentcore/app.py)
or a small FastAPI wrapper on Hugging Face Spaces, Render, or Cloud Run free tiers.)

[`agentcore/app.py`](agentcore/app.py) wraps the graph in `BedrockAgentCoreApp`, which is the
HTTP server AgentCore runs inside a container.

```bash
# run the AgentCore server locally first
python agentcore/app.py            # serves http://localhost:8080/invocations

# then deploy (separate CLI package)
pip install bedrock-agentcore-starter-toolkit
agentcore configure --entrypoint agentcore/app.py
agentcore launch
agentcore invoke '{"regulation": "Personal data must be deleted within 12 months of account closure."}'
```

> Exact SDK/CLI flags move fast — if a name differs, check the current
> `bedrock-agentcore` docs; the shape (an `@app.entrypoint` function + `app.run()`) is stable.

## How to level it up (good interview talking points)

- **Make the researcher truly tool-calling.** Replace the manual `web_search()` call with
  `from langgraph.prebuilt import create_react_agent` so the LLM *decides* when to search.
- **Turn the supervisor into a loop** that re-plans until it has enough context (add a
  conditional edge back to `researcher`).
- **Add an LLM-as-judge** for citation faithfulness in `eval/` and push the dataset to
  LangSmith (the `langsmith-evaluator` skill helps).
- **Swap the mock ticketing tool** for a real ServiceNow/Jira REST call.

## Project layout

```
src/regwatch/
  config.py        settings + DRY_RUN switch
  llm.py           Bedrock model factory (or offline fake)
  state.py         the shared graph state
  graph.py         LangGraph wiring
  nodes/           the 6 agents
  tools/           web_search, ticketing
  rag/             ingest (chunk+embed), retriever
agentcore/app.py   AgentCore Runtime entrypoint
eval/              dataset + accuracy metrics
scripts/           run_local, ingest_policies
tests/             offline end-to-end tests
data/policies/     sample internal policy corpus
```
