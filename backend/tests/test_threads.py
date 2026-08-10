from fastapi.testclient import TestClient


def test_analyze_thread_response(
    client: TestClient,
    sample_thread_payload: dict,
) -> None:
    response = client.post("/api/v1/threads/analyze", json={"thread": sample_thread_payload})
    assert response.status_code == 200
    data = response.json()

    assert data["threadId"] == "t3_abc123"
    assert "summary" in data
    assert isinstance(data["keyPoints"], list)
    assert "discussionSummary" in data
    assert "consensus" in data
    assert isinstance(data["disagreements"], list)
    assert isinstance(data["bestComments"], list)


def test_analyze_thread_always_fresh(
    client: TestClient,
    sample_thread_payload: dict,
    mock_summary_generate,
) -> None:
    client.post("/api/v1/threads/analyze", json={"thread": sample_thread_payload})
    mock_summary_generate.reset_mock()

    response = client.post("/api/v1/threads/analyze", json={"thread": sample_thread_payload})
    assert response.status_code == 200
    assert response.json()["cached"] is False
    mock_summary_generate.assert_called_once()


def test_analyze_thread_force_refresh(
    client: TestClient,
    sample_thread_payload: dict,
    mock_summary_generate,
) -> None:
    client.post("/api/v1/threads/analyze", json={"thread": sample_thread_payload})
    mock_summary_generate.reset_mock()

    response = client.post(
        "/api/v1/threads/analyze",
        json={"thread": sample_thread_payload, "forceRefresh": True},
    )
    assert response.status_code == 200
    assert response.json()["cached"] is False
    mock_summary_generate.assert_called_once()


def test_index_thread(client: TestClient, sample_thread_payload: dict) -> None:
    response = client.post("/api/v1/threads/index", json={"thread": sample_thread_payload})
    assert response.status_code == 200
    data = response.json()
    assert data["threadId"] == "t3_abc123"
    assert data["status"] == "accepted"
    assert data["chunksIndexed"] >= 1


def test_index_thread_filters_deleted(client: TestClient, sample_thread_payload: dict) -> None:
    payload = sample_thread_payload.copy()
    payload["comments"] = [
        {"id": "c1", "author": "x", "body": "[deleted]", "score": 0, "parentId": None, "depth": 0},
    ]
    response = client.post("/api/v1/threads/index", json={"thread": payload})
    assert response.status_code == 400


def test_analyze_validation_error(client: TestClient) -> None:
    response = client.post("/api/v1/threads/analyze", json={"thread": {"title": "missing fields"}})
    assert response.status_code == 422
