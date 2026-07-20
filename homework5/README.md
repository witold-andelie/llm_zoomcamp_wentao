# Module 5: Monitoring Homework
# LLM Zoomcamp 2026

Instrument a text-search RAG with **OpenTelemetry**: spans for each step,
token/cost attributes, a custom **SQLite span exporter**, and analysis of
trace data for the homework questions.

## Files

| File | Role |
|------|------|
| `homework.py` | End-to-end runner for Q1–Q6 |
| `rag_traced.py` | `RAGTraced` subclass (`rag` / `search` / `llm` spans) |
| `sqlite_exporter.py` | Custom `SpanExporter` → SQLite |
| `rag_helper.py` | RAG base (Responses + Chat Completions) |
| `starter.py` | Load 72 lesson pages + minsearch index |
| `cost.py` | Simple token cost helper |
| `otel_setup.py` | TracerProvider helper |
| `answers.md` | Homework answers with explanations |
| `results.txt` | Auto-generated summary from a live run |
| `traces.db` | SQLite spans from the live run (4 RAG calls) |
| `llm-zoomcamp-hw5/` | Full project created during the homework process (uv venv, lockfile) |

## Setup

```bash
# From this directory
uv venv
uv pip install -r requirements.txt
# or: uv sync   # if using pyproject.toml

# API key (OpenAI or any OpenAI-compatible provider)
cp .env.example .env
# edit .env and set OPENAI_API_KEY (and optional OPENAI_BASE_URL / LLM_MODEL)
```

## Run

```bash
# Full homework (4 traced RAG calls → console + SQLite → answers)
python homework.py
```

Query used throughout:

> How does the agentic loop keep calling the model until it stops?

## Answers (summary)

| Question | Answer |
|----------|--------|
| Q1 How many spans per trace? | **3** |
| Q2 Input tokens (closest) | **7000** |
| Q3 LLM duration (typical) | **Over 2000ms** |
| Q4 Span names in SQLite | **rag, search, and llm** |
| Q5 Slowest span (excl. rag) | **llm** |
| Q6 Input-token stability | **They're identical** |

See `answers.md` for observed values and explanations.

## Architecture (short)

```
RAGTraced.rag()          → span "rag"
  └─ search()            → span "search"
  └─ llm()               → span "llm"  (+ input_tokens, output_tokens, cost)
        ↓
SimpleSpanProcessor
  ├─ ConsoleSpanExporter
  └─ SQLiteSpanExporter  → traces.db
```

## Submission

https://courses.datatalks.club/llm-zoomcamp-2026/homework/hw5

Homework brief:  
https://github.com/DataTalksClub/llm-zoomcamp/blob/main/cohorts/2026/05-monitoring/homework.md
