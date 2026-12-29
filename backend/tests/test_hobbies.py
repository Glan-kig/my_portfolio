import pytest
from fastapi import status
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_hobby_crud_and_duplicate_conflict(
    client: AsyncClient,
    auth_headers: dict,
):
    payload = {"name": "Photography"}
    create_response = await client.post(
        "/api/v1/hobbies", json=payload, headers=auth_headers
    )
    assert create_response.status_code == status.HTTP_201_CREATED
    hobby_id = create_response.json()["id"]

    duplicate_response = await client.post(
        "/api/v1/hobbies", json=payload, headers=auth_headers
    )
    assert duplicate_response.status_code == status.HTTP_409_CONFLICT

    list_response = await client.get("/api/v1/hobbies")
    assert list_response.status_code == status.HTTP_200_OK
    assert [item["name"] for item in list_response.json()] == ["Photography"]

    update_response = await client.patch(
        f"/api/v1/hobbies/{hobby_id}",
        json={"name": "Hiking"},
        headers=auth_headers,
    )
    assert update_response.status_code == status.HTTP_200_OK
    assert update_response.json()["name"] == "Hiking"

    delete_response = await client.delete(
        f"/api/v1/hobbies/{hobby_id}", headers=auth_headers
    )
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT

    missing_response = await client.patch(
        f"/api/v1/hobbies/{hobby_id}",
        json={"name": "Reading"},
        headers=auth_headers,
    )
    assert missing_response.status_code == status.HTTP_404_NOT_FOUND

    missing_delete = await client.delete(
        f"/api/v1/hobbies/{hobby_id}", headers=auth_headers
    )
    assert missing_delete.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_create_hobby_requires_auth(client: AsyncClient):
    response = await client.post("/api/v1/hobbies", json={"name": "Hiking"})
    assert response.status_code == status.HTTP_401_UNAUTHORIZED