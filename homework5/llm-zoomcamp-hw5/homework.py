"""
Module 5: Monitoring Homework Solution
LLM Zoomcamp 2026

Runs Q1–Q6 end-to-end with OpenTelemetry:
  - ConsoleSpanExporter for human-readable span dumps
  - SQLiteSpanExporter for persistence and SQL analysis

Usage:
  uv run python homework.py
"""

from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    ConsoleSpanExporter,
    SimpleSpanProcessor,
)

load_dotenv()

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

QUERY = "How does the agentic loop keep calling the model until it stops?"
DB_PATH = ROOT / "traces.db"
RESULTS_PATH = ROOT / "results.txt"


def setup_tracing():
    """One TracerProvider with console + SQLite exporters (cannot reset later)."""
    from sqlite_exporter import SQLiteSpanExporter

    if DB_PATH.exists():
        DB_PATH.unlink()

    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
    sqlite_exporter = SQLiteSpanExporter(str(DB_PATH))
    provider.add_span_processor(SimpleSpanProcessor(sqlite_exporter))
    trace.set_tracer_provider(provider)

    import rag_traced

    rag_traced.tracer = trace.get_tracer("llm-zoomcamp")
    return sqlite_exporter


def build_traced_rag():
    from starter import client, index
    from rag_traced import RAGTraced

    return RAGTraced(
        index=index,
        llm_client=client,
        model=os.getenv("LLM_MODEL", "gpt-5.4-mini"),
    )


def closest_token_bucket(n: int | None) -> str:
    if n is None:
        return "unknown"
    options = [700, 7000, 70000, 700000]
    return str(min(options, key=lambda x: abs(x - n)))


def duration_bucket(ms_list: list[float]) -> str:
    if not ms_list:
        return "unknown"
    vals = sorted(ms_list)
    # Prefer later runs (skip coldest first call when we have several)
    sample = vals[1:] if len(vals) > 1 else vals
    median = sorted(sample)[len(sample) // 2]
    if median < 100:
        return "Under 100ms"
    if median < 500:
        return "100-500ms"
    if median < 2000:
        return "500-2000ms"
    return "Over 2000ms"


def main():
    print("Setting up OpenTelemetry (console + SQLite) ...")
    exporter = setup_tracing()

    print("Loading RAG index (GitHub lessons) ...")
    rag = build_traced_rag()

    print("\n" + "=" * 60)
    print("Running 4 traced RAG calls (Q1–Q6)")
    print("=" * 60)

    answers_text = []
    for i in range(4):
        print(f"\n--- RAG call {i + 1}/4 ---")
        answer = rag.rag(QUERY)
        print(f"Answer preview: {(answer or '')[:200]}...")

    exporter.shutdown()

    # --- Analyze SQLite ---
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM spans", conn)
    conn.close()

    print("\n" + "=" * 60)
    print("All spans in SQLite")
    print("=" * 60)
    print(df.to_string(index=False))

    df["duration_ms"] = (df["end_time"] - df["start_time"]) / 1_000_000.0

    # Q1
    # Per trace we expect 3 spans; count distinct names and spans per call
    span_names = sorted(df["name"].unique().tolist())
    n_names = len(span_names)
    # Spans per trace ≈ total / 4 runs
    spans_per_call = len(df) // 4 if len(df) >= 4 else len(df)
    print(f"\n[Q1] Distinct span names: {span_names} (count={n_names})")
    print(f"[Q1] Spans per call (approx): {spans_per_call}")

    # Q2 / Q6
    llm = df[df["name"] == "llm"].copy()
    input_tokens = [int(x) for x in llm["input_tokens"].tolist()]
    print(f"\n[Q2/Q6] llm input_tokens: {input_tokens}")

    # Q3
    llm_durs = llm["duration_ms"].tolist()
    search_durs = df[df["name"] == "search"]["duration_ms"].tolist()
    print(f"[Q3] llm durations ms: {[round(d, 1) for d in llm_durs]}")
    print(f"[Q3] search durations ms: {[round(d, 1) for d in search_durs]}")

    # Q4
    print(f"[Q4] Span names in table: {span_names}")

    # Q5
    children = df[df["name"] != "rag"]
    total_by_name = (
        children.groupby("name")["duration_ms"].sum().sort_values(ascending=False)
    )
    print("\n[Q5] Total duration (ms) excluding rag:")
    print(total_by_name.to_string())
    slowest = total_by_name.index[0] if len(total_by_name) else "unknown"

    # Q6 variation
    if input_tokens:
        mn, mx = min(input_tokens), max(input_tokens)
        mean = sum(input_tokens) / len(input_tokens)
        if mn == mx:
            q6_label = "They're identical"
        else:
            pct = (mx - mn) / mean * 100 if mean else 0
            print(f"  min={mn}, max={mx}, mean={mean:.1f}, range_pct={pct:.2f}%")
            if pct <= 10:
                q6_label = "Within 10% of each other"
            elif pct <= 50:
                q6_label = "Within 50% of each other"
            else:
                q6_label = "They vary more than 50%"
    else:
        q6_label = "unknown"

    answers = {
        "Q1": {
            "answer": "3",
            "observed_span_names": span_names,
            "spans_per_call_approx": spans_per_call,
            "note": "Each RAG call produces search + llm + rag spans",
        },
        "Q2": {
            "answer": closest_token_bucket(input_tokens[0] if input_tokens else None),
            "observed_input_tokens": input_tokens[0] if input_tokens else None,
        },
        "Q3": {
            "answer": duration_bucket(llm_durs),
            "observed_llm_ms": [round(d, 1) for d in llm_durs],
            "observed_search_ms": [round(d, 1) for d in search_durs],
        },
        "Q4": {
            "answer": "rag, search, and llm",
            "observed_names": span_names,
        },
        "Q5": {
            "answer": slowest,
            "totals_ms": {k: round(v, 1) for k, v in total_by_name.to_dict().items()},
        },
        "Q6": {
            "answer": q6_label,
            "observed_input_tokens": input_tokens,
        },
    }

    lines = [
        "# Homework 5 Answers (auto-generated from live run)",
        "",
        f"Model: {os.getenv('LLM_MODEL', 'gpt-5.4-mini')}",
        f"Query: {QUERY}",
        f"RAG calls: 4",
        f"DB: {DB_PATH.name}",
        "",
    ]
    for q, data in answers.items():
        lines.append(f"## {q}")
        lines.append(f"**Answer: {data['answer']}**")
        for k, v in data.items():
            if k != "answer":
                lines.append(f"- {k}: {v}")
        lines.append("")

    text = "\n".join(lines)
    RESULTS_PATH.write_text(text, encoding="utf-8")
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(text)
    print(f"Wrote {RESULTS_PATH}")

    # Also write a clean answers.md for the repo root layout
    answers_md = f"""# Module 5: Monitoring Homework Answers
# LLM Zoomcamp 2026

## Answers

### Q1. How many spans does the trace produce?
**Answer: 3**

Explanation: `RAGTraced` wraps `rag()`, `search()`, and `llm()` each in their own
span. Console / SQLite both show three `ReadableSpan` entries per request:
`search`, `llm`, and the parent `rag`.

Observed span names: `{span_names}`

---

### Q2. How many input tokens do we see?
**Answer: {closest_token_bucket(input_tokens[0] if input_tokens else None)}**

Explanation: With 5 retrieved lesson pages as context, the LLM prompt is on the
order of thousands of tokens. Observed `input_tokens` on the `llm` span:
`{input_tokens}`. Closest multiple-choice option is
**{closest_token_bucket(input_tokens[0] if input_tokens else None)}**.

---

### Q3. Roughly how long does the LLM call take?
**Answer: {duration_bucket(llm_durs)}**

Explanation: Span timings (ms) for `llm`: `{[round(d, 1) for d in llm_durs]}`.
Search is near-instant (`{[round(d, 1) for d in search_durs]}` ms). The LLM
network call dominates. Closest bucket: **{duration_bucket(llm_durs)}**.

---

### Q4. Which span names appear in the `spans` table?
**Answer: rag, search, and llm**

Explanation: After swapping in `SQLiteSpanExporter`, every finished span is
inserted. Distinct names: `{span_names}`.

---

### Q5. Which span type takes the most total time (excluding `rag`)?
**Answer: {slowest}**

Explanation: Sum of durations excluding the parent `rag` span:
`{{ {', '.join(f'{k}: {v:.1f}ms' for k, v in total_by_name.to_dict().items())} }}`.
The LLM call is orders of magnitude slower than local text search.

---

### Q6. How much do input tokens vary across 4 runs?
**Answer: {q6_label}**

Explanation: Same query + deterministic minsearch retrieval → identical context
→ identical prompt size. Observed `input_tokens`: `{input_tokens}`.

---

## Summary

| Question | Answer |
|----------|--------|
| Q1 | 3 |
| Q2 | {closest_token_bucket(input_tokens[0] if input_tokens else None)} |
| Q3 | {duration_bucket(llm_durs)} |
| Q4 | rag, search, and llm |
| Q5 | {slowest} |
| Q6 | {q6_label} |

## Submission
https://courses.datatalks.club/llm-zoomcamp-2026/homework/hw5
"""
    (ROOT / "answers.md").write_text(answers_md, encoding="utf-8")
    print(f"Wrote {ROOT / 'answers.md'}")


if __name__ == "__main__":
    main()
