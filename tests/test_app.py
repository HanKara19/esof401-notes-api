import pytest

from app.main import app
from app.store import store


@pytest.fixture
def client():
    store.reset()  # every test starts with an empty store
    with app.test_client() as client:
        yield client


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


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
    assert client.get("/notes").get_json()["count"] == 2


def test_missing_note_returns_404(client):
    assert client.get("/notes?id=99").status_code == 404


def test_invalid_input_returns_400(client):
    assert client.get("/notes?id=abc").status_code == 400
    assert client.post("/notes", json={"content": "no title"}).status_code == 400


def test_simulated_failure_returns_500(client):
    assert client.get("/notes?fail=1").status_code == 500


def test_metrics_endpoint(client):
    client.get("/notes")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert b"http_requests_total" in response.data
