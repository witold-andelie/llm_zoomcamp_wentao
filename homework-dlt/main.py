"""Run the FAQ agent with Logfire instrumentation (Q1)."""

from dotenv import load_dotenv

load_dotenv()

import os
from collections import Counter

import logfire
from opentelemetry.sdk.trace import ReadableSpan, TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    SpanExporter,
    SpanExportResult,
)

from agent import SearchDeps, faq_agent
from ingest import build_index, load_faq_data

# --------------------------------------------------------------------------- #
# Local span collector (works with or without a Logfire cloud token)
# --------------------------------------------------------------------------- #


class CollectingSpanExporter(SpanExporter):
    def __init__(self):
        self.spans: list[ReadableSpan] = []

    def export(self, spans):
        self.spans.extend(spans)
        return SpanExportResult.SUCCESS

    def shutdown(self):
        return None

    def force_flush(self, timeout_millis: int = 30000):
        return True


collector = CollectingSpanExporter()


def configure_logfire():
    token = os.getenv("LOGFIRE_TOKEN", "").strip()
    if token:
        logfire.configure(token=token)
        print("Logfire: sending to cloud (LOGFIRE_TOKEN set)")
    else:
        # Local-only: still produces OTel spans so we can count them for Q1
        logfire.configure(send_to_logfire=False)
        print("Logfire: local-only (set LOGFIRE_TOKEN to send to cloud)")

    logfire.instrument_pydantic_ai()

    # Attach our collector (ProxyTracerProvider also exposes add_span_processor)
    from opentelemetry import trace

    tp = trace.get_tracer_provider()
    try:
        tp.add_span_processor(SimpleSpanProcessor(collector))
        print(f"Attached span collector to {type(tp).__name__}")
    except Exception as e:
        print(f"Warning: could not attach CollectingSpanExporter: {e}")


def main():
    configure_logfire()

    print("Loading FAQ data ...")
    documents = load_faq_data()
    index = build_index(documents)
    deps = SearchDeps(index=index)

    question = os.getenv(
        "AGENT_QUESTION",
        "How do I run Ollama locally?",
    )
    print(f"\nQuestion: {question}\n")

    result = faq_agent.run_sync(question, deps=deps)
    print("--- Agent answer ---")
    print(result.output)

    # Q1: count spans from this agent run
    names = [s.name for s in collector.spans]
    print("\n=== Q1: Spans produced ===")
    print(f"Total spans: {len(names)}")
    print("By name:")
    for name, count in Counter(names).most_common():
        print(f"  {count:3d}  {name}")

    # Closest multiple-choice option
    options = [1, 5, 15, 30]
    closest = min(options, key=lambda x: abs(x - len(names)))
    print(f"\nClosest option: {closest} (observed {len(names)})")

    # Token usage if present on spans
    total_in = 0
    for s in collector.spans:
        attrs = dict(s.attributes or {})
        for key in (
            "gen_ai.usage.input_tokens",
            "input_tokens",
        ):
            if key in attrs and attrs[key] is not None:
                total_in += int(attrs[key])
                break
    print(f"\nSum of input tokens on spans (if present): {total_in}")
    return result


if __name__ == "__main__":
    main()
