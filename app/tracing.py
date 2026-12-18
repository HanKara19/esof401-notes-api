# Step 1: Import the OpenTelemetry pieces
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from app.config import SERVICE_NAME, tracing_enabled


def setup_tracing(app):
    # Step 2: Do nothing unless OTEL_ENABLED=true (tests run without Jaeger)
    if not tracing_enabled():
        return

    # Step 3: Name our service and send spans in batches over OTLP/HTTP.
    # The exporter reads the Jaeger address from OTEL_EXPORTER_OTLP_ENDPOINT.
    provider = TracerProvider(resource=Resource.create({"service.name": SERVICE_NAME}))
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(provider)

    # Step 4: Create a span for every Flask request, except health and metrics
    FlaskInstrumentor().instrument_app(app, excluded_urls="health,metrics")
