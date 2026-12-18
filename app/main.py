import logging
import time

from flask import Flask, Response, g, jsonify, request
from opentelemetry import trace
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from werkzeug.exceptions import HTTPException

from app.logging_config import setup_logging
from app.metrics import NOTES_TOTAL, REQUEST_COUNT, REQUEST_LATENCY
from app.store import store
from app.tracing import setup_tracing

logger = setup_logging()
app = Flask(__name__)
setup_tracing(app)
tracer = trace.get_tracer("notes-api")
NOTES_TOTAL.set_function(store.count)
START_TIME = time.monotonic()


# ---------- Metrics and logs for every request ----------

@app.before_request
def start_timer():
    g.start = time.perf_counter()


@app.after_request
def record_request(response):
    endpoint = request.url_rule.rule if request.url_rule else "unknown"
    if endpoint in ("/health", "/metrics"):
        return response  # monitoring traffic is not counted

    duration = time.perf_counter() - g.get("start", time.perf_counter())
    status = response.status_code
    REQUEST_COUNT.labels(request.method, endpoint, status).inc()
    REQUEST_LATENCY.labels(request.method, endpoint).observe(duration)

    level = logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO
    logger.log(level, "request completed", extra={"fields": {
        "method": request.method,
        "path": request.full_path.rstrip("?"),
        "status": status,
        "duration_ms": round(duration * 1000, 2),
    }})
    return response


@app.errorhandler(Exception)
def handle_error(error):
    if isinstance(error, HTTPException):
        return jsonify({"error": error.description}), error.code
    logger.exception("unhandled error")
    return jsonify({"error": "internal server error"}), 500


# ---------- Endpoints ----------

@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "service": "notes-api",
        "uptime_seconds": round(time.monotonic() - START_TIME, 1),
    })


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.get("/notes")
def get_notes():
    simulate_problems()

    raw_id = request.args.get("id")
    if raw_id is None:
        notes = store.list_all()
        return jsonify({"count": len(notes), "notes": notes})

    try:
        note_id = int(raw_id)
    except ValueError:
        return jsonify({"error": "id must be a number"}), 400

    note = store.get(note_id)
    if note is None:
        return jsonify({"error": f"note {note_id} not found"}), 404
    return jsonify(note)


@app.post("/notes")
def create_note():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "body must be a JSON object"}), 400

    title, content = data.get("title"), data.get("content")
    if not (isinstance(title, str) and title.strip() and isinstance(content, str) and content.strip()):
        return jsonify({"error": "title and content are required"}), 400

    note = store.add(title.strip(), content.strip())
    logger.info("note created", extra={"fields": {"note_id": note["id"]}})
    return jsonify(note), 201


def simulate_problems():
    """For the demonstration: ?delay=2 makes a slow request, ?fail=1 causes a 500 error."""
    delay = request.args.get("delay", type=float)
    if delay:
        with tracer.start_as_current_span("slow_operation"):
            time.sleep(min(delay, 5))
    if request.args.get("fail") == "1":
        raise RuntimeError("simulated failure")


logger.info("application started")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
