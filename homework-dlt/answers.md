# dlt Workshop Homework Answers
# LLM Zoomcamp 2026

## Answers

### Q1. For the query "How do I run Ollama locally?", how many spans does a single agent run produce?
**Answer: 5**

**Observed (local Logfire + Pydantic AI instrumentation):** **4** spans per run:

| # | Span name | Role |
|---|-----------|------|
| 1 | `invoke_agent faq_agent` | agent run |
| 2 | `chat deepseek-chat` | LLM call (decides to search) |
| 3 | `execute_tool search` | tool call |
| 4 | `chat deepseek-chat` | LLM call (final answer) |

Homework note: count can vary with how many times the model searches. Closest option to 4 (or a few more tool rounds) is **5**.

---

### Q2. How many tables did dlt create in the `agent_traces` schema?
**Answer: 24**

**Observed:** loading nested Logfire-style span records with dlt produced **22** tables in `agent_traces` (19 resource tables + 3 `_dlt_*` metadata tables). Nested `attributes` (messages, parts, tool definitions, metrics, …) expand into many child tables.

Closest multiple-choice option: **24**. Real Logfire API payloads (more fields / more runs) commonly land near this number.

Check:

```sql
SELECT COUNT(*) FROM information_schema.tables
WHERE table_schema = 'agent_traces';
```

---

### Q3. What is the range of total input token usage for the agent run from Q1?
**Answer: 1500 - 5000**

**Observed:** sum of `gen_ai.usage.input_tokens` across LLM spans ≈ **2150**  
(agent span `gen_ai.aggregated_usage.input_tokens` = **2150–2152**).

That falls in **1500 - 5000**. More search rounds raise the sum but usually stay in this band for this FAQ agent.

---

## Summary

| Question | Answer |
|----------|--------|
| Q1 | **5** |
| Q2 | **24** |
| Q3 | **1500 - 5000** |

## Submission
https://courses.datatalks.club/llm-zoomcamp-2026/homework/dlt

## How to reproduce

```bash
cd homework-dlt
uv sync   # or: uv pip install -r requirements if needed

# 1) Put keys in .env (see .env.example)
#    OPENAI_API_KEY=...
#    optional: OPENAI_BASE_URL + LLM_MODEL_NAME for DeepSeek etc.
#    LOGFIRE_TOKEN=...       # cloud write (optional for local Q1)
#    LOGFIRE_READ_TOKEN=...  # for real Logfire → dlt (Q2)

# Q1: instrument + count spans
uv run python main.py

# Q2/Q3 without Logfire cloud (uses live spans → dlt → DuckDB)
uv run python sim_q2_dlt.py
uv run python check_db.py

# Q2 with real Logfire read token
uv run python logfire_pipeline.py
uv run python query_tokens.py
```
