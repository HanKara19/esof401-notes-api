# Step 1: Read settings from environment variables (never hardcode secrets or IDs)
import os

SERVICE_NAME = "notes-api"
STUDENT_ID = os.getenv("STUDENT_ID", "unknown")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


# Step 2: Demo mode is read on every request so tests can switch it on and off
def demo_mode_enabled():
    return os.getenv("DEMO_MODE", "false").lower() == "true"


def tracing_enabled():
    return os.getenv("OTEL_ENABLED", "false").lower() == "true"
