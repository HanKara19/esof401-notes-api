import os

from prometheus_client import Counter, Gauge, Histogram

REQUEST_COUNT = Counter(
    "http_requests_total", "Total number of HTTP requests", ["method", "endpoint", "status"]
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds", "HTTP request duration in seconds", ["method", "endpoint"]
)
NOTES_TOTAL = Gauge("notes_total", "Number of notes currently stored")

# Shows the student IDs on the Grafana dashboard without writing them into the repository
APP_INFO = Gauge("app_info", "Application information", ["student_id"])
APP_INFO.labels(student_id=os.getenv("STUDENT_ID", "unknown")).set(1)
