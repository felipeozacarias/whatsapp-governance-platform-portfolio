from fastapi.testclient import TestClient


def test_seeded_dashboard(client: TestClient) -> None:
    response = client.get("/api/v1/dashboard/summary")
    assert response.status_code == 200
    payload = response.json()
    assert payload["contacts"] == 3
    assert payload["conversations"] == 3
    assert payload["messages"] == 3
    assert payload["active_subjects"] == 3
    assert payload["high_priority_subjects"] == 2
    assert payload["domains"]["recruitment"] == 1
    assert payload["domains"]["legal"] == 1
    assert payload["domains"]["fiscal"] == 1
