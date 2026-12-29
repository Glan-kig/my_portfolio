from unittest.mock import AsyncMock

import pytest
from fastapi import status
from httpx import AsyncClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.mark.asyncio
async def test_education_crud_and_date_validation(
    client: AsyncClient,
    auth_headers: dict,
):
    invalid_create = await client.post(
        "/api/v1/educations",
        json={
            "institution": "Example University",
            "degree": "BSc",
            "start_date": "2024-01-01",
            "end_date": "2023-12-31",
        },
        headers=auth_headers,
    )
    assert invalid_create.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    create_response = await client.post(
        "/api/v1/educations",
        json={
            "institution": "Example University",
            "degree": "BSc",
            "field": "Computer Science",
            "start_date": "2020-09-01",
            "end_date": "2024-06-30",
        },
        headers=auth_headers,
    )
    assert create_response.status_code == status.HTTP_201_CREATED
    education_id = create_response.json()["id"]

    list_response = await client.get("/api/v1/educations")
    assert list_response.status_code == status.HTTP_200_OK
    assert len(list_response.json()) == 1
    assert list_response.json()[0]["id"] == education_id

    update_response = await client.patch(
        f"/api/v1/educations/{education_id}",
        json={"degree": "MSc"},
        headers=auth_headers,
    )
    assert update_response.status_code == status.HTTP_200_OK
    assert update_response.json()["degree"] == "MSc"

    invalid_update = await client.patch(
        f"/api/v1/educations/{education_id}",
        json={"end_date": "2019-01-01"},
        headers=auth_headers,
    )
    assert invalid_update.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    delete_response = await client.delete(
        f"/api/v1/educations/{education_id}",
        headers=auth_headers,
    )
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT

    missing_response = await client.patch(
        f"/api/v1/educations/{education_id}",
        json={"degree": "PhD"},
        headers=auth_headers,
    )
    assert missing_response.status_code == status.HTTP_404_NOT_FOUND

    missing_delete = await client.delete(
        f"/api/v1/educations/{education_id}", headers=auth_headers
    )
    assert missing_delete.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_create_education_requires_auth(client: AsyncClient):
    response = await client.post(
        "/api/v1/educations",
        json={
            "institution": "Example University",
            "degree": "BSc",
            "start_date": "2020-09-01",
        },
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_education_integrity_error_rolls_back(
    client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict,
    monkeypatch: pytest.MonkeyPatch,
):
    rollback = AsyncMock()
    monkeypatch.setattr(
        db_session,
        "commit",
        AsyncMock(side_effect=IntegrityError("INSERT", {}, Exception("duplicate"))),
    )
    monkeypatch.setattr(db_session, "rollback", rollback)

    response = await client.post(
        "/api/v1/educations",
        json={
            "institution": "Example University",
            "degree": "BSc",
            "start_date": "2020-09-01",
        },
        headers=auth_headers,
    )

    assert response.status_code == status.HTTP_409_CONFLICT
    rollback.assert_awaited_once()