import json
import logging
import os
import sys
from datetime import datetime, timezone

STUDENT_ID = os.getenv("STUDENT_ID", "unknown")


class JsonFormatter(logging.Formatter):
    """Writes every log record as one JSON line."""

    def format(self, record):
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "service": "notes-api",
            "student_id": STUDENT_ID,
        }
        entry.update(getattr(record, "fields", {}))
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry)


def setup_logging():
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler], force=True)
    logging.getLogger("werkzeug").setLevel(logging.WARNING)  # hide Flask's plain-text access log
    return logging.getLogger("notes-api")
