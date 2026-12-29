import pytest
from fastapi import status
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_language_crud_and_validation(
    client: AsyncClient,
    auth_headers: dict,
):
    invalid_response = await client.post(
        "/api/v1/languages",
        json={"name": "Klingon", "level": "fluent"},
        headers=auth_headers,
    )
    assert invalid_response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    payload = {"name": "French", "level": "advanced"}
    create_response = await client.post(
        "/api/v1/languages", json=payload, headers=auth_headers
    )
    assert create_response.status_code == status.HTTP_201_CREATED
    language_id = create_response.json()["id"]

    duplicate_response = await client.post(
        "/api/v1/languages", json=payload, headers=auth_headers
    )
    assert duplicate_response.status_code == status.HTTP_409_CONFLICT

    list_response = await client.get("/api/v1/languages")
    assert list_response.status_code == status.HTTP_200_OK
    assert [item["name"] for item in list_response.json()] == ["French"]

    update_response = await client.patch(
        f"/api/v1/languages/{language_id}",
        json={"level": "expert"},
        headers=auth_headers,
    )
    assert update_response.status_code == status.HTTP_200_OK
    assert update_response.json()["level"] == "expert"

    delete_response = await client.delete(
        f"/api/v1/languages/{language_id}", headers=auth_headers
    )
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT

    missing_response = await client.delete(
        f"/api/v1/languages/{language_id}", headers=auth_headers
    )
    assert missing_response.status_code == status.HTTP_404_NOT_FOUND

    missing_update = await client.patch(
        f"/api/v1/languages/{language_id}",
        json={"name": "Missing"},
        headers=auth_headers,
    )
    assert missing_update.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_create_language_requires_auth(client: AsyncClient):
    response = await client.post(
        "/api/v1/languages", json={"name": "French"}
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED