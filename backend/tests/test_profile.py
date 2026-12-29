import pytest
from fastapi import status
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models import User


@pytest.mark.asyncio
async def test_profile_update_is_reflected_in_public_portfolio(
    client: AsyncClient,
    auth_headers: dict,
):
    update_response = await client.patch(
        "/api/v1/profile",
        json={
            "title": "Senior Backend Developer",
            "location": "Paris",
            "contact_email": "public@example.com",
        },
        headers=auth_headers,
    )
    assert update_response.status_code == status.HTTP_200_OK
    assert update_response.json()["title"] == "Senior Backend Developer"
    assert update_response.json()["location"] == "Paris"

    portfolio_response = await client.get("/api/v1/portfolio")
    assert portfolio_response.status_code == status.HTTP_200_OK
    assert portfolio_response.json()["title"] == "Senior Backend Developer"
    assert portfolio_response.json()["contact_email"] == "public@example.com"


@pytest.mark.asyncio
async def test_profile_update_requires_auth(client: AsyncClient):
    response = await client.patch(
        "/api/v1/profile", json={"title": "Unauthorized change"}
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_profile_update_rejects_invalid_email(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.patch(
        "/api/v1/profile",
        json={"contact_email": "not-an-email"},
        headers=auth_headers,
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


@pytest.mark.asyncio
async def test_public_portfolio_returns_404_without_profile(client: AsyncClient):
    response = await client.get("/api/v1/portfolio")
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_profile_update_returns_404_when_admin_has_no_profile(
    client: AsyncClient,
    db_session: AsyncSession,
):
    user = User(
        username="profileless",
        email="profileless@example.com",
        hashed_password=get_password_hash("strongpassword123"),
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()

    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": "profileless@example.com", "password": "strongpassword123"},
    )
    token = login_response.json()["access_token"]
    response = await client.patch(
        "/api/v1/profile",
        json={"title": "No profile"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND