# Step 1: Import the libraries and our own modules
import logging
import time

from flask import Flask, Response, g, jsonify, request
from opentelemetry import trace
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from werkzeug.exceptions import HTTPException

from app.config import SERVICE_NAME, STUDENT_ID, demo_mode_enabled
from app.logging_config import setup_logging
from app.metrics import REQUEST_COUNT, REQUEST_LATENCY
from app.store import store
from app.tracing import setup_tracing

# Step 2: Create the app and switch on logging and tracing
logger = setup_logging()
app = Flask(__name__)
setup_tracing(app)
tracer = trace.get_tracer(SERVICE_NAME)
START_TIME = time.monotonic()

# Requests to these paths are not counted as application traffic
OPERATIONAL_PATHS = {"/health", "/metrics"}


# Step 3: Start a timer before every request
@app.before_request
def start_timer():
    g.start_time = time.perf_counter()


# Step 4: After every request, record metrics and write one JSON log line
@app.after_request
def record_request(response):
    endpoint = request.url_rule.rule if request.url_rule else "unmatched"
    if endpoint in OPERATIONAL_PATHS:
        return response

    duration = time.perf_counter() - g.get("start_time", time.perf_counter())
    status = response.status_code

    REQUEST_COUNT.labels(request.method, endpoint, str(status)).inc()
    REQUEST_LATENCY.labels(request.method, endpoint).observe(duration)

    if status >= 500:
        level = logging.ERROR
    elif status >= 400:
        level = logging.WARNING
    else:
        level = logging.INFO

    logger.log(level, "request completed", extra={"fields": {
        "method": request.method,
        "path": request.full_path.rstrip("?"),
        "endpoint": endpoint,
        "status": status,
        "duration_ms": round(duration * 1000, 2),
    }})
    return response


# Step 5: Turn any error into a JSON response (and log unexpected ones)
@app.errorhandler(Exception)
def handle_error(error):
    if isinstance(error, HTTPException):
        return jsonify({"error": error.description}), error.code
    logger.exception("unhandled error")
    return jsonify({"error": "internal server error"}), 500


# Step 6: Health endpoint
@app.route("/health", methods=["GET"])
def health():
    uptime = round(time.monotonic() - START_TIME, 1)
    return jsonify({
        "status": "ok",
        "service": SERVICE_NAME,
        "uptime_seconds": uptime,
    }), 200


# Step 7: Metrics endpoint scraped by Prometheus
@app.route("/metrics", methods=["GET"])
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


# Step 8: Demo mode helpers: ?delay=<seconds> makes a slow request, ?fail=1 raises an error
def run_demo_options():
    if not demo_mode_enabled():
        return

    delay = request.args.get("delay")
    if delay:
        seconds = min(float(delay), 5.0)
        with tracer.start_as_current_span("simulated_slow_work") as span:
            span.set_attribute("demo.delay_seconds", seconds)
            logger.warning("simulated slow request", extra={"fields": {"delay_seconds": seconds}})
            time.sleep(seconds)

    if request.args.get("fail") == "1":
        raise RuntimeError("simulated failure")


# Step 9: List all notes, or return a single note when ?id= is given
@app.route("/notes", methods=["GET"])
def get_notes():
    run_demo_options()
    raw_id = request.args.get("id")

    if raw_id is None:
        notes = store.list_all()
        return jsonify({"count": len(notes), "notes": notes}), 200

    try:
        note_id = int(raw_id)
    except ValueError:
        return jsonify({"error": "id must be an integer"}), 400

    note = store.get(note_id)
    if note is None:
        logger.warning("note not found", extra={"fields": {"note_id": note_id}})
        return jsonify({"error": f"note {note_id} not found"}), 404

    return jsonify(note), 200


# Step 10: Create a new note from the JSON request body
@app.route("/notes", methods=["POST"])
def create_note():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "request body must be a JSON object"}), 400

    title = data.get("title")
    content = data.get("content")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "title is required"}), 400
    if not isinstance(content, str) or not content.strip():
        return jsonify({"error": "content is required"}), 400

    note = store.add(title.strip(), content.strip())
    logger.info("note created", extra={"fields": {"note_id": note["id"]}})
    return jsonify(note), 201


# Step 11: Log once when the app is loaded
logger.info("application started", extra={"fields": {"student_id": STUDENT_ID}})

# Step 12: Start the development server when this file is run directly
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
