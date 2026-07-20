"""OpenTelemetry tracer provider helpers for the homework."""

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    ConsoleSpanExporter,
    SimpleSpanProcessor,
    SpanExporter,
)


def setup_tracer(exporter: SpanExporter | None = None, name: str = "llm-zoomcamp"):
    """Configure a global TracerProvider and return a named Tracer.

    If no exporter is given, uses ConsoleSpanExporter (Q1–Q3).
    """
    provider = TracerProvider()
    if exporter is None:
        exporter = ConsoleSpanExporter()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    return trace.get_tracer(name)
