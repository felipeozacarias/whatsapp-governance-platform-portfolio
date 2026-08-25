from fastapi.testclient import TestClient


def test_create_subject(client: TestClient) -> None:
    conversation_id = client.get("/api/v1/conversations").json()[0]["id"]
    response = client.post(
        "/api/v1/subjects",
        json={
            "title": "Acompanhar retorno fictício",
            "domain": "recruitment",
            "priority": "medium",
            "conversation_id": conversation_id,
        },
    )
    assert response.status_code == 201
    assert response.json()["domain"] == "recruitment"


def test_subject_rejects_unknown_conversation(client: TestClient) -> None:
    response = client.post(
        "/api/v1/subjects",
        json={
            "title": "Assunto inválido",
            "domain": "legal",
            "conversation_id": "missing",
        },
    )
    assert response.status_code == 422
