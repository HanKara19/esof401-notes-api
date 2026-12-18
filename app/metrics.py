# Step 1: Import the Prometheus client
from prometheus_client import Counter, Gauge, Histogram

from app.config import SERVICE_NAME, STUDENT_ID
from app.store import store

# Step 2: Count every request by method, endpoint and status code
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status"],
)

# Step 3: Measure how long each request takes
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5),
)

# Step 4: Report how many notes are stored right now
NOTES_TOTAL = Gauge("notes_total", "Number of notes currently stored")
NOTES_TOTAL.set_function(store.count)

# Step 5: Expose the service name and student id so the dashboard can show them
APP_INFO = Gauge("app_info", "Static application information", ["service", "student_id"])
APP_INFO.labels(service=SERVICE_NAME, student_id=STUDENT_ID).set(1)
