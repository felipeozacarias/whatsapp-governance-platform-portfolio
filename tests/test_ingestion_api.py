from fastapi.testclient import TestClient


def test_connector_status_is_explicitly_read_only(client: TestClient) -> None:
    response = client.get("/api/v1/ingestion/whatsapp-web/status")
    assert response.status_code == 200
    assert response.json()["read_only"] is True
    assert response.json()["live_connection_attempted"] is False


def test_mock_ingestion_and_authorization_update(client: TestClient) -> None:
    ingestion = client.post("/api/v1/ingestion/mock")
    assert ingestion.status_code == 200
    assert ingestion.json()["imported_messages"] == 1

    conversations = client.get("/api/v1/conversations").json()
    imported = next(item for item in conversations if item["external_id"] == "mock-conversation-1")
    update = client.patch(
        f"/api/v1/conversations/{imported['id']}/authorization",
        json={"authorization_state": "blocked"},
    )
    assert update.status_code == 200
    assert update.json()["authorization_state"] == "blocked"
