import pytest
from fastapi import status
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_root_and_health_endpoints(client: AsyncClient):
    root_response = await client.get("/")
    assert root_response.status_code == status.HTTP_200_OK
    assert root_response.json()["status"] == "online"

    health_response = await client.get("/health")
    assert health_response.status_code == status.HTTP_200_OK
    assert health_response.json() == {
        "status": "healthy",
        "database": "connected",
    }