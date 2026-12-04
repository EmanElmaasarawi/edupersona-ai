import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from app.core.config import Settings  # noqa: E402
from app.main import create_app  # noqa: E402


def make_client(**overrides) -> TestClient:
    options = {"llm_provider": "mock", "retriever": "keyword", **overrides}
    return TestClient(create_app(Settings(_env_file=None, **options)))


def chat_body(session_id: str, question: str = "ما هو التبخر؟") -> dict:
    return {"session_id": session_id, "lesson_id": "water-cycle",
            "section_id": "intro", "question": question}


def new_session(client: TestClient) -> str:
    response = client.post("/api/sessions", json={"lesson_id": "water-cycle"})
    assert response.status_code == 201
    return response.json()["session_id"]


def test_get_lesson():
    client = make_client()
    assert len(client.get("/api/lessons/water-cycle").json()["sections"]) == 5
    missing = client.get("/api/lessons/nope")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "lesson_not_found"


def test_chat_flow():
    client = make_client()
    session_id = new_session(client)
    data = client.post("/api/chat", json=chat_body(session_id)).json()
    assert data["grounded"] and data["citations"][0]["page"] == 2
    updated = client.patch(f"/api/sessions/{session_id}", json={"current_section_id": "collection"})
    assert updated.json()["current_section_id"] == "collection"


def test_validation_and_size_limit():
    client = make_client()
    session_id = new_session(client)
    assert client.post("/api/chat", json=chat_body(session_id, "")).status_code == 422
    assert client.post("/api/chat", json=chat_body(session_id, "س" * 20000)).status_code == 413


def test_rate_limit():
    client = make_client(rate_limit_requests=2)
    session_id = new_session(client)
    codes = [client.post("/api/chat", json=chat_body(session_id)).status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_openapi_documents_contracts():
    paths = make_client().get("/openapi.json").json()["paths"]
    assert {"/api/lessons/{lesson_id}", "/api/sessions", "/api/chat"} <= set(paths)
