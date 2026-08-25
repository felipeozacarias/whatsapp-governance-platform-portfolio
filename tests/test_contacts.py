from fastapi.testclient import TestClient


def test_create_and_list_contact(client: TestClient) -> None:
    create_response = client.post(
        "/api/v1/contacts",
        json={
            "display_name": "Contato fictício adicional",
            "phone_number": "+5500000000099",
            "authorization_state": "metadata_only",
        },
    )
    assert create_response.status_code == 201
    assert create_response.json()["display_name"] == "Contato fictício adicional"

    list_response = client.get("/api/v1/contacts")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 4


def test_duplicate_phone_is_rejected(client: TestClient) -> None:
    payload = {
        "display_name": "Duplicado",
        "phone_number": "+5500000000001",
        "authorization_state": "authorized",
    }
    response = client.post("/api/v1/contacts", json=payload)
    assert response.status_code == 409
