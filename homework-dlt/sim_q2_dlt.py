"""
Simulate Q2 without a Logfire cloud account:
export live agent spans (same nested attributes Logfire stores),
load them with dlt into DuckDB dataset agent_traces, count tables.
"""

from __future__ import annotations

import json
from pathlib import Path

import dlt
from dotenv import load_dotenv
from opentelemetry import trace
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult

import logfire

load_dotenv()

from agent import SearchDeps, faq_agent
from ingest import build_index, load_faq_data


class CollectingSpanExporter(SpanExporter):
    def __init__(self):
        self.spans = []

    def export(self, spans):
        self.spans.extend(spans)
        return SpanExportResult.SUCCESS

    def shutdown(self):
        return None

    def force_flush(self, timeout_millis: int = 30000):
        return True


def span_to_record(span) -> dict:
    """Shape a ReadableSpan like a Logfire /records row."""
    attrs = dict(span.attributes or {})
    # Nested JSON fields Logfire stores as objects/arrays in attributes
    nested = {}
    flat = {}
    for k, v in attrs.items():
        if isinstance(v, str) and v and v[0] in "{[":
            try:
                nested[k] = json.loads(v)
                continue
            except json.JSONDecodeError:
                pass
        nested[k] = v
        flat[k] = v

    return {
        "span_name": span.name,
        "trace_id": format(span.context.trace_id, "032x") if span.context else None,
        "span_id": format(span.context.span_id, "016x") if span.context else None,
        "parent_span_id": (
            format(span.parent.span_id, "016x") if span.parent else None
        ),
        "start_time": span.start_time,
        "end_time": span.end_time,
        "otel_scope_name": "pydantic-ai",
        "attributes": nested,
        # also put common token keys at top level like Logfire SQL projections
        "gen_ai.usage.input_tokens": attrs.get("gen_ai.usage.input_tokens"),
        "gen_ai.usage.output_tokens": attrs.get("gen_ai.usage.output_tokens"),
        "message": attrs.get("logfire.msg") or span.name,
    }


def main():
    collector = CollectingSpanExporter()
    logfire.configure(send_to_logfire=False, console=False)
    logfire.instrument_pydantic_ai()
    trace.get_tracer_provider().add_span_processor(SimpleSpanProcessor(collector))

    print("Running agent to produce nested spans ...")
    docs = load_faq_data()
    index = build_index(docs)
    result = faq_agent.run_sync(
        "How do I run Ollama locally?",
        deps=SearchDeps(index=index),
    )
    print("Answer preview:", (result.output or "")[:120], "...")
    print("Spans:", len(collector.spans))

    records = [span_to_record(s) for s in collector.spans]
    Path("sample_records.json").write_text(
        json.dumps(records, default=str, indent=2)[:200000],
        encoding="utf-8",
    )

    @dlt.resource(name="records", write_disposition="replace")
    def records_resource():
        yield from records

    @dlt.source(name="logfire")
    def source():
        yield records_resource()

    pipeline = dlt.pipeline(
        pipeline_name="logfire_agent_traces",
        destination="duckdb",
        dataset_name="agent_traces",
    )
    info = pipeline.run(source())
    print(info)

    with pipeline.sql_client() as client:
        n = list(
            client.execute_sql(
                """
                SELECT COUNT(*) FROM information_schema.tables
                WHERE table_schema = 'agent_traces'
                """
            )
        )[0][0]
        print(f"\n=== Q2 (simulated Logfire→dlt nesting): {n} tables ===")

        tables = list(
            client.execute_sql(
                """
                SELECT table_name FROM information_schema.tables
                WHERE table_schema = 'agent_traces'
                ORDER BY table_name
                """
            )
        )
        for t in tables:
            print(" ", t[0])

        # Q3 from flattened columns if present
        try:
            rows = list(
                client.execute_sql(
                    """
                    SELECT span_name, "gen_ai.usage.input_tokens"
                    FROM agent_traces.records
                    """
                )
            )
            print("\nInput tokens per record:")
            total = 0
            for name, tok in rows:
                print(f"  {name}: {tok}")
                if tok is not None:
                    total += int(tok)
            print(f"Sum (may include nulls only on tool spans): {total}")
        except Exception as e:
            print("token columns:", e)

        # Prefer summing only chat/llm spans
        try:
            s = list(
                client.execute_sql(
                    """
                    SELECT SUM(CAST("gen_ai.usage.input_tokens" AS BIGINT))
                    FROM agent_traces.records
                    WHERE "gen_ai.usage.input_tokens" IS NOT NULL
                    """
                )
            )[0][0]
            print(f"\n=== Q3 sum input tokens: {s} ===")
        except Exception as e:
            print(e)


if __name__ == "__main__":
    main()
