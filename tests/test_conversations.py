from fastapi.testclient import TestClient


def test_create_conversation_with_legacy_boolean(
    client: TestClient,
) -> None:
    contact_id = client.get("/api/v1/contacts").json()[0]["id"]

    response = client.post(
        "/api/v1/conversations",
        json={
            "title": "Nova conversa fictícia",
            "is_group": False,
            "authorization_state": "metadata_only",
            "participant_ids": [contact_id],
        },
    )

    assert response.status_code == 201

    body = response.json()
    assert body["title"] == "Nova conversa fictícia"
    assert body["is_group"] is False
    assert body["conversation_type"] == "individual"
    assert body["classification_source"] == "legacy_boolean_compatibility"
    assert body["classification_confidence"] == "medium"


def test_create_conversation_with_explicit_type(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/conversations",
        json={
            "title": "Grupo declarado",
            "conversation_type": "group",
        },
    )

    assert response.status_code == 201

    body = response.json()
    assert body["is_group"] is True
    assert body["conversation_type"] == "group"
    assert body["classification_source"] == "manual_declaration"
    assert body["classification_confidence"] == "high"


def test_create_conversation_without_type_is_unknown(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/conversations",
        json={
            "title": "Classificação pendente",
        },
    )

    assert response.status_code == 201

    body = response.json()
    assert body["is_group"] is False
    assert body["conversation_type"] == "unknown"
    assert body["classification_source"] == "unresolved"
    assert body["classification_confidence"] == "none"


def test_conflicting_manual_classification_is_rejected(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/conversations",
        json={
            "title": "Conflito",
            "conversation_type": "group",
            "is_group": False,
        },
    )

    assert response.status_code == 422


def test_unknown_participant_is_rejected(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/conversations",
        json={
            "title": "Inválida",
            "participant_ids": ["missing"],
        },
    )

    assert response.status_code == 422
