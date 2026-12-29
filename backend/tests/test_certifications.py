import pytest
from httpx import AsyncClient
from fastapi import status


@pytest.mark.asyncio
async def test_certification_crud_and_file_url(
    client: AsyncClient, 
    auth_headers: dict
):
    payload = {
        "name": "AWS Cloud Practitioner",
        "issuer": "AWS",
        "issue_date": "2026-01-15",
        "expiration_date": "2029-01-15",
        "credential_id": "ABC-123",
        "credential_url": "https://www.credly.com/badges/example",
        "file_url": "https://cdn.example.com/certs/aws.pdf",
    }
    invalid_create = await client.post(
        "/api/v1/certifications",
        json={**payload, "expiration_date": "2025-01-01"},
        headers=auth_headers,
    )
    assert invalid_create.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    create_res = await client.post("/api/v1/certifications", json=payload, headers=auth_headers)
    assert create_res.status_code == status.HTTP_201_CREATED
    cert = create_res.json()
    assert cert["file_url"] == "https://cdn.example.com/certs/aws.pdf"

    # Liste publique
    list_res = await client.get("/api/v1/certifications")
    assert list_res.status_code == status.HTTP_200_OK
    assert len(list_res.json()) == 1

    update_res = await client.patch(
        f"/api/v1/certifications/{cert['id']}",
        json={"issuer": "Amazon"},
        headers=auth_headers,
    )
    assert update_res.status_code == status.HTTP_200_OK
    assert update_res.json()["issuer"] == "Amazon"

    url_update = await client.patch(
        f"/api/v1/certifications/{cert['id']}",
        json={"credential_url": "https://example.com/credential"},
        headers=auth_headers,
    )
    assert url_update.status_code == status.HTTP_200_OK
    assert url_update.json()["credential_url"] == "https://example.com/credential"

    # Date d'expiration antérieure à la date d'obtention -> 422
    bad_patch = await client.patch(
        f"/api/v1/certifications/{cert['id']}",
        json={"expiration_date": "2025-01-01"},
        headers=auth_headers,
    )
    assert bad_patch.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    # Suppression
    assert (
        (await client.delete(f"/api/v1/certifications/{cert['id']}", headers=auth_headers)).status_code
        == status.HTTP_204_NO_CONTENT
    )

    missing_update = await client.patch(
        f"/api/v1/certifications/{cert['id']}",
        json={"issuer": "Missing"},
        headers=auth_headers,
    )
    assert missing_update.status_code == status.HTTP_404_NOT_FOUND

    missing_delete = await client.delete(
        f"/api/v1/certifications/{cert['id']}", headers=auth_headers
    )
    assert missing_delete.status_code == status.HTTP_404_NOT_FOUND