# Step 1: Import the libraries
import json
import logging
import sys
from datetime import datetime, timezone

from opentelemetry import trace

from app.config import LOG_LEVEL, SERVICE_NAME, STUDENT_ID


# Step 2: Turn every log record into one JSON line
class JsonFormatter(logging.Formatter):
    def format(self, record):
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
            "service": SERVICE_NAME,
            "student_id": STUDENT_ID,
        }

        # Step 3: Add the request details passed with extra={"fields": {...}}
        fields = getattr(record, "fields", None)
        if fields:
            entry.update(fields)

        # Step 4: Add the trace id so a log line can be matched to a Jaeger trace
        span_context = trace.get_current_span().get_span_context()
        if span_context.is_valid:
            entry["trace_id"] = format(span_context.trace_id, "032x")

        # Step 5: Add the stack trace for errors
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(entry)


# Step 6: Send all logs to stdout in JSON format
def setup_logging():
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())

    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(LOG_LEVEL)

    # Hide Flask's plain-text access log; we write our own JSON request log
    logging.getLogger("werkzeug").setLevel(logging.WARNING)

    return logging.getLogger(SERVICE_NAME)
