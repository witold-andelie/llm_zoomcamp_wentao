"""
Q3: Sum gen_ai.usage.input_tokens for the Ollama agent run.

Works on:
  1) Live spans collected in-process (if you just ran main.py collector), OR
  2) DuckDB agent_traces loaded by logfire_pipeline.py

Usage:
  uv run python query_tokens.py
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import duckdb
from dotenv import load_dotenv

load_dotenv()

DB_CANDIDATES = [
    Path("logfire_agent_traces.duckdb"),
    Path(".dlt/pipelines/logfire_agent_traces/logfire_agent_traces.duckdb"),
]


def find_db() -> Path | None:
    for p in DB_CANDIDATES:
        if p.exists():
            return p
    # search cwd
    for p in Path(".").glob("**/*.duckdb"):
        return p
    return None


def extract_input_tokens(obj) -> list[int]:
    """Recursively find gen_ai.usage.input_tokens values in nested structures."""
    found: list[int] = []
    if obj is None:
        return found
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = str(k)
            if key in (
                "gen_ai.usage.input_tokens",
                "input_tokens",
            ) or key.endswith("input_tokens"):
                try:
                    found.append(int(v))
                except (TypeError, ValueError):
                    pass
            found.extend(extract_input_tokens(v))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(extract_input_tokens(item))
    elif isinstance(obj, str):
        # try parse JSON strings
        s = obj.strip()
        if s.startswith("{") or s.startswith("["):
            try:
                found.extend(extract_input_tokens(json.loads(s)))
            except json.JSONDecodeError:
                pass
        # also regex in raw text
        for m in re.finditer(r'"gen_ai\.usage\.input_tokens"\s*:\s*(\d+)', obj):
            found.append(int(m.group(1)))
        for m in re.finditer(r'"input_tokens"\s*:\s*(\d+)', obj):
            found.append(int(m.group(1)))
    return found


def main():
    db = find_db()
    if not db:
        print("No DuckDB file found. Run logfire_pipeline.py first.")
        return

    print(f"Opening {db}")
    con = duckdb.connect(str(db), read_only=True)

    tables = con.execute(
        """
        SELECT table_schema, table_name
        FROM information_schema.tables
        WHERE table_schema NOT IN ('information_schema', 'pg_catalog', 'main')
        ORDER BY 1, 2
        """
    ).fetchall()
    print(f"Tables ({len(tables)}):")
    for schema, name in tables:
        print(f"  {schema}.{name}")

    n_agent = con.execute(
        """
        SELECT COUNT(*) FROM information_schema.tables
        WHERE table_schema = 'agent_traces'
        """
    ).fetchone()[0]
    print(f"\n=== Q2: tables in agent_traces: {n_agent} ===")

    # Pull all text-ish columns and search for input tokens
    all_tokens: list[int] = []
    for schema, name in tables:
        if schema != "agent_traces":
            continue
        cols = con.execute(
            f"""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = ? AND table_name = ?
            """,
            [schema, name],
        ).fetchall()
        # dump a sample of rows as JSON via duckdb
        try:
            rows = con.execute(f'SELECT * FROM "{schema}"."{name}" LIMIT 200').fetchdf()
            for _, row in rows.iterrows():
                all_tokens.extend(extract_input_tokens(row.to_dict()))
        except Exception as e:
            print(f"  skip {schema}.{name}: {e}")

    # de-dupe conservatively: keep all (sum across LLM calls is the goal)
    total = sum(all_tokens)
    print(f"\nFound token values (may include nested duplicates): {all_tokens[:50]}...")
    print(f"Count of token fields found: {len(all_tokens)}")
    print(f"Sum: {total}")

    ranges = [
        (100, 500, "100 - 500"),
        (1500, 5000, "1500 - 5000"),
        (10000, 20000, "10000 - 20000"),
        (50000, 100000, "50000 - 100000"),
    ]
    label = "unknown"
    for lo, hi, lab in ranges:
        if lo <= total <= hi:
            label = lab
            break
    # if sum is huge due to double-counting, try unique median path
    print(f"\n=== Q3 range (raw sum): {label} (total={total}) ===")

    # Also try direct column if dlt flattened it
    for schema, name in tables:
        if schema != "agent_traces":
            continue
        cols = [
            c[0]
            for c in con.execute(
                """
                SELECT column_name FROM information_schema.columns
                WHERE table_schema = ? AND table_name = ?
                """,
                [schema, name],
            ).fetchall()
        ]
        token_cols = [c for c in cols if "input_token" in c.lower()]
        if token_cols:
            print(f"Token-like columns on {schema}.{name}: {token_cols}")
            for c in token_cols:
                try:
                    s = con.execute(
                        f'SELECT SUM(TRY_CAST("{c}" AS BIGINT)) FROM "{schema}"."{name}"'
                    ).fetchone()[0]
                    print(f"  SUM({c}) = {s}")
                except Exception as e:
                    print(f"  SUM({c}) failed: {e}")

    con.close()


if __name__ == "__main__":
    main()
