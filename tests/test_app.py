# Step 1: Import pytest, the app and the store
import pytest

from app.main import app
from app.store import store


# Step 2: Give every test a fresh store and a test client
@pytest.fixture
def client():
    store.reset()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


# Step 3: Health endpoint
def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


# Step 4: Create a note and read it back
def test_create_and_get_note(client):
    created = client.post("/notes", json={"title": "First", "content": "Hello"})
    assert created.status_code == 201
    note_id = created.get_json()["id"]

    response = client.get(f"/notes?id={note_id}")
    assert response.status_code == 200
    assert response.get_json()["title"] == "First"


def test_list_notes(client):
    client.post("/notes", json={"title": "A", "content": "1"})
    client.post("/notes", json={"title": "B", "content": "2"})

    response = client.get("/notes")
    assert response.status_code == 200
    assert response.get_json()["count"] == 2


# Step 5: Error cases
def test_missing_note_returns_404(client):
    assert client.get("/notes?id=99").status_code == 404


def test_invalid_id_returns_400(client):
    assert client.get("/notes?id=abc").status_code == 400


def test_note_without_title_returns_400(client):
    response = client.post("/notes", json={"content": "No title"})
    assert response.status_code == 400


def test_non_json_body_returns_400(client):
    response = client.post("/notes", data="not json", content_type="text/plain")
    assert response.status_code == 400


# Step 6: Metrics endpoint
def test_metrics_endpoint_exposes_request_counter(client):
    client.get("/notes")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert b"http_requests_total" in response.data


# Step 7: Demo mode
def test_demo_failure_returns_500_when_enabled(client, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    assert client.get("/notes?fail=1").status_code == 500


def test_demo_options_ignored_when_disabled(client, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "false")
    assert client.get("/notes?fail=1").status_code == 200
