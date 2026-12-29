import pytest
from httpx import AsyncClient
from fastapi import status
from app.models import User


@pytest.mark.asyncio
async def test_get_public_portfolio(
    client: AsyncClient, 
    admin_user: User
):
    res = await client.get("/api/v1/portfolio")
    assert res.status_code == status.HTTP_200_OK
    data = res.json()
    assert data["first_name"] == "Glan"
    assert "projects" in data
    assert "certifications" in data
    assert "contacts" not in data  # Ne doit jamais être exposé publiquement


@pytest.mark.asyncio
async def test_contact_lifecycle(
    client: AsyncClient, 
    admin_user: User, 
    auth_headers: dict
):
    # Envoi public
    create_res = await client.post(
        "/api/v1/contacts",
        json={
            "sender_name": "Recruteur",
            "sender_email": "hr@company.com",
            "subject": "Opportunité",
            "message": "Bonjour, votre profil nous intéresse beaucoup.",
        },
    )
    assert create_res.status_code == status.HTTP_201_CREATED
    contact_id = create_res.json()["id"]
    assert create_res.json()["is_read"] is False

    # Lecture protégée
    assert (await client.get("/api/v1/contacts")).status_code == status.HTTP_401_UNAUTHORIZED
    list_res = await client.get("/api/v1/contacts?unread_only=true", headers=auth_headers)
    assert list_res.status_code == status.HTTP_200_OK
    assert len(list_res.json()) == 1

    # Marquer comme lu
    patch_res = await client.patch(
        f"/api/v1/contacts/{contact_id}",
        json={"is_read": True},
        headers=auth_headers,
    )
    assert patch_res.status_code == status.HTTP_200_OK
    assert patch_res.json()["is_read"] is True

    unread_res = await client.get(
        "/api/v1/contacts?unread_only=true", headers=auth_headers
    )
    assert unread_res.status_code == status.HTTP_200_OK
    assert unread_res.json() == []

    all_contacts_res = await client.get(
        "/api/v1/contacts", headers=auth_headers
    )
    assert all_contacts_res.status_code == status.HTTP_200_OK
    assert len(all_contacts_res.json()) == 1
    assert all_contacts_res.json()[0]["is_read"] is True

    # Suppression
    del_res = await client.delete(f"/api/v1/contacts/{contact_id}", headers=auth_headers)
    assert del_res.status_code == status.HTTP_204_NO_CONTENT

    missing_patch = await client.patch(
        f"/api/v1/contacts/{contact_id}",
        json={"is_read": False},
        headers=auth_headers,
    )
    assert missing_patch.status_code == status.HTTP_404_NOT_FOUND

    missing_delete = await client.delete(
        f"/api/v1/contacts/{contact_id}", headers=auth_headers
    )
    assert missing_delete.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_contact_submission_returns_404_without_profile(client: AsyncClient):
    response = await client.post(
        "/api/v1/contacts",
        json={
            "sender_name": "Recruiter",
            "sender_email": "hr@example.com",
            "subject": "Hello",
            "message": "I would like to get in touch.",
        },
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND