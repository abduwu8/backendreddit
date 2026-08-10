from fastapi.testclient import TestClient


def test_chat_response(client: TestClient) -> None:
    payload = {
        "threadId": "t3_abc123",
        "question": "What is the best way to start?",
    }

    response = client.post("/api/v1/chat", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["threadId"] == "t3_abc123"
    assert data["question"] == payload["question"]
    assert data["answer"] == "Mock LLM answer based on retrieved comments."
    assert isinstance(data["sources"], list)
    if data["sources"]:
        assert "commentId" in data["sources"][0]
        assert "similarity" in data["sources"][0]
        assert "text" in data["sources"][0]


def test_chat_validation_error(client: TestClient) -> None:
    response = client.post("/api/v1/chat", json={"threadId": "t3_abc123", "question": ""})
    assert response.status_code == 422
