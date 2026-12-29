import pytest
from fastapi import status
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_skill_crud_and_duplicate_conflict(
    client: AsyncClient,
    auth_headers: dict,
):
    payload = {"name": "FastAPI", "category": "Backend", "level": "advanced"}
    create_response = await client.post(
        "/api/v1/skills", json=payload, headers=auth_headers
    )
    assert create_response.status_code == status.HTTP_201_CREATED
    skill_id = create_response.json()["id"]

    duplicate_response = await client.post(
        "/api/v1/skills", json=payload, headers=auth_headers
    )
    assert duplicate_response.status_code == status.HTTP_409_CONFLICT

    list_response = await client.get("/api/v1/skills")
    assert list_response.status_code == status.HTTP_200_OK
    assert [item["name"] for item in list_response.json()] == ["FastAPI"]

    update_response = await client.patch(
        f"/api/v1/skills/{skill_id}",
        json={"level": "expert"},
        headers=auth_headers,
    )
    assert update_response.status_code == status.HTTP_200_OK
    assert update_response.json()["level"] == "expert"

    delete_response = await client.delete(
        f"/api/v1/skills/{skill_id}", headers=auth_headers
    )
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT

    missing_response = await client.delete(
        f"/api/v1/skills/{skill_id}", headers=auth_headers
    )
    assert missing_response.status_code == status.HTTP_404_NOT_FOUND

    missing_update = await client.patch(
        f"/api/v1/skills/{skill_id}",
        json={"name": "Missing"},
        headers=auth_headers,
    )
    assert missing_update.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_create_skill_requires_auth(client: AsyncClient):
    response = await client.post(
        "/api/v1/skills", json={"name": "FastAPI"}
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED