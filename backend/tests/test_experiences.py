import pytest
from fastapi import status
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_experience_crud_and_date_validation(
    client: AsyncClient,
    auth_headers: dict,
):
    invalid_create = await client.post(
        "/api/v1/experiences",
        json={
            "company_name": "Example Co",
            "role": "Developer",
            "start_date": "2024-01-01",
            "end_date": "2023-12-31",
        },
        headers=auth_headers,
    )
    assert invalid_create.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    create_response = await client.post(
        "/api/v1/experiences",
        json={
            "company_name": "Example Co",
            "role": "Developer",
            "start_date": "2020-01-01",
            "end_date": "2024-01-01",
        },
        headers=auth_headers,
    )
    assert create_response.status_code == status.HTTP_201_CREATED
    experience_id = create_response.json()["id"]

    list_response = await client.get("/api/v1/experiences")
    assert list_response.status_code == status.HTTP_200_OK
    assert [item["id"] for item in list_response.json()] == [experience_id]

    update_response = await client.patch(
        f"/api/v1/experiences/{experience_id}",
        json={"role": "Senior Developer"},
        headers=auth_headers,
    )
    assert update_response.status_code == status.HTTP_200_OK
    assert update_response.json()["role"] == "Senior Developer"

    invalid_update = await client.patch(
        f"/api/v1/experiences/{experience_id}",
        json={"end_date": "2019-01-01"},
        headers=auth_headers,
    )
    assert invalid_update.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    delete_response = await client.delete(
        f"/api/v1/experiences/{experience_id}",
        headers=auth_headers,
    )
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT

    missing_response = await client.delete(
        f"/api/v1/experiences/{experience_id}",
        headers=auth_headers,
    )
    assert missing_response.status_code == status.HTTP_404_NOT_FOUND

    missing_update = await client.patch(
        f"/api/v1/experiences/{experience_id}",
        json={"role": "Missing"},
        headers=auth_headers,
    )
    assert missing_update.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_create_experience_requires_auth(client: AsyncClient):
    response = await client.post(
        "/api/v1/experiences",
        json={
            "company_name": "Example Co",
            "role": "Developer",
            "start_date": "2020-01-01",
        },
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED