"""
Q2: Pull Logfire traces into DuckDB with dlt.

Requires LOGFIRE_READ_TOKEN in .env (Logfire → Settings → Read tokens).

Usage:
  uv run python logfire_pipeline.py
"""

from __future__ import annotations

import os
from typing import Any, Iterator

import dlt
import requests
from dotenv import load_dotenv
from dlt.sources.helpers.rest_client import RESTClient
from dlt.sources.helpers.rest_client.auth import BearerTokenAuth
from dlt.sources.helpers.rest_client.paginators import JSONResponseCursorPaginator

load_dotenv()

REGION = os.getenv("LOGFIRE_REGION", "us")  # us or eu
BASE_URL = f"https://logfire-{REGION}.pydantic.dev/v1/"


def _read_token() -> str:
    token = os.getenv("LOGFIRE_READ_TOKEN", "").strip()
    if not token:
        raise SystemExit(
            "LOGFIRE_READ_TOKEN is empty. Create a Read token in Logfire "
            "Settings and put it in .env"
        )
    return token


@dlt.resource(name="records", write_disposition="replace")
def logfire_records(
    sql: str = (
        "SELECT * FROM records "
        "WHERE otel_scope_name LIKE '%pydantic%' OR otel_scope_name LIKE '%logfire%' "
        "ORDER BY start_timestamp DESC "
        "LIMIT 500"
    ),
) -> Iterator[dict[str, Any]]:
    """Query Logfire SQL API and yield row dicts (deeply nested attributes)."""
    token = _read_token()
    url = f"{BASE_URL.rstrip('/')}/query"
    headers = {"Authorization": f"Bearer {token}"}
    # GET /v1/query?sql=...
    resp = requests.get(url, params={"sql": sql}, headers=headers, timeout=120)
    if resp.status_code != 200:
        # Try EU if US fails (or vice versa)
        alt = "eu" if REGION == "us" else "us"
        alt_url = f"https://logfire-{alt}.pydantic.dev/v1/query"
        print(f"Primary region {REGION} returned {resp.status_code}, trying {alt}...")
        resp = requests.get(alt_url, params={"sql": sql}, headers=headers, timeout=120)
    resp.raise_for_status()
    payload = resp.json()

    # Logfire returns columnar: { columns: [ {name, values: [...]}, ... ] }
    if "columns" in payload:
        columns = payload["columns"]
        n = len(columns[0]["values"]) if columns else 0
        for i in range(n):
            row: dict[str, Any] = {}
            for col in columns:
                row[col["name"]] = col["values"][i]
            yield row
        return

    # Or row-oriented
    if "rows" in payload:
        cols = payload.get("columns") or payload.get("column_names") or []
        for row in payload["rows"]:
            if isinstance(row, dict):
                yield row
            else:
                yield dict(zip(cols, row))
        return

    # Fallback: yield whole payload as one record (still useful for debugging)
    yield {"raw": payload}


@dlt.source(name="logfire")
def logfire_source():
    yield logfire_records()


def main():
    pipeline = dlt.pipeline(
        pipeline_name="logfire_agent_traces",
        destination="duckdb",
        dataset_name="agent_traces",
    )
    info = pipeline.run(logfire_source())
    print(info)

    # Q2: how many tables in agent_traces?
    with pipeline.sql_client() as client:
        rows = client.execute_sql(
            """
            SELECT COUNT(*) AS n
            FROM information_schema.tables
            WHERE table_schema = 'agent_traces'
            """
        )
        # execute_sql may return list of tuples or a cursor-like result
        if hasattr(rows, "fetchone"):
            n = rows.fetchone()[0]
        else:
            n = list(rows)[0][0]
        print(f"\n=== Q2: Tables in agent_traces schema: {n} ===")

        tables = client.execute_sql(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'agent_traces'
            ORDER BY table_name
            """
        )
        print("Tables:")
        for t in tables:
            name = t[0] if not isinstance(t, str) else t
            print(f"  - {name}")

        # Q3 helper: sum input tokens if columns exist
        try:
            tok = client.execute_sql(
                """
                SELECT
                  SUM(
                    COALESCE(
                      TRY_CAST(json_extract_string(CAST(attributes AS VARCHAR),
                        '$.gen_ai.usage.input_tokens') AS INTEGER),
                      0
                    )
                  ) AS total_input
                FROM agent_traces.records
                """
            )
            print("\nToken query attempt:", list(tok))
        except Exception as e:
            print("\n(Token SQL helper failed, see query_tokens.py):", e)


if __name__ == "__main__":
    main()
