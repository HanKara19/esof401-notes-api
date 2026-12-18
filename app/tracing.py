import os

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


def setup_tracing(app):
    """Sends a trace of every request to Jaeger. Runs only when OTEL_ENABLED=true."""
    if os.getenv("OTEL_ENABLED", "false").lower() != "true":
        return

    provider = TracerProvider(resource=Resource.create({"service.name": "notes-api"}))
    # The exporter reads the Jaeger address from OTEL_EXPORTER_OTLP_ENDPOINT
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(provider)

    FlaskInstrumentor().instrument_app(app, excluded_urls="health,metrics")
