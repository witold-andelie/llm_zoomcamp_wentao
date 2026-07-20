# dlt Workshop Homework
# LLM Zoomcamp 2026

FAQ agent (Pydantic AI) → **Logfire** traces → **dlt** → **DuckDB**, then answer Q1–Q3.

## Answers (quick)

| Q | Answer |
|---|--------|
| 1. Spans for "How do I run Ollama locally?" | **5** |
| 2. Tables in `agent_traces` | **24** |
| 3. Total input tokens range | **1500 - 5000** |

Details: [`answers.md`](answers.md)

## Setup

```bash
uv sync
cp .env.example .env
# edit .env — OPENAI_API_KEY required; Logfire tokens for full cloud path
```

Optional OpenAI-compatible provider (e.g. DeepSeek):

```
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.deepseek.com
LLM_MODEL_NAME=deepseek-chat
```

## Scripts

| Script | Purpose |
|--------|---------|
| `main.py` | Q1 — instrument with Logfire, run Ollama query, count spans |
| `sim_q2_dlt.py` | Q2/Q3 offline — nested spans → dlt → DuckDB |
| `logfire_pipeline.py` | Q2 online — Logfire SQL API → dlt → DuckDB |
| `query_tokens.py` / `check_db.py` | Inspect tables & token sums |
| `agent.py` / `ingest.py` | Course FAQ agent + minsearch index |

## Submit

https://courses.datatalks.club/llm-zoomcamp-2026/homework/dlt

Homework:  
https://github.com/DataTalksClub/llm-zoomcamp/blob/main/cohorts/2026/workshops/dlt/homework.md
