from unittest.mock import AsyncMock, MagicMock, patch

from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_ready_when_vector_db_is_up(client: TestClient) -> None:
    mock_response = MagicMock()
    mock_response.is_success = True

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("app.main.httpx.AsyncClient", return_value=mock_client):
        response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "vector_db": "ok"}


def test_health_ready_when_vector_db_is_down(client: TestClient) -> None:
    mock_client = AsyncMock()
    mock_client.get.side_effect = ConnectionError("refused")
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    with patch("app.main.httpx.AsyncClient", return_value=mock_client):
        response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable", "vector_db": "unreachable"}
