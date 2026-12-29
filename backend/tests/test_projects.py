import pytest
from httpx import AsyncClient
from fastapi import status

@pytest.mark.asyncio
async def test_project_crud_with_skills(
    client: AsyncClient, 
    auth_headers: dict
):
    # Crée une compétence
    skill_res = await client.post(
        "/api/v1/skills",
        json={"name": "FastAPI", "category": "Backend", "level": "advanced"},
        headers=auth_headers,
    )
    assert skill_res.status_code == status.HTTP_201_CREATED
    skill_id = skill_res.json()["id"]

    # Crée un projet lié à cette compétence
    proj_payload = {
        "name": "Portfolio API",
        "slug": "portfolio-api",
        "description": "Backend FastAPI avec SQLAlchemy et Neon.",
        "is_featured": True,
        "skill_ids": [skill_id],
    }
    create_res = await client.post("/api/v1/projects", json=proj_payload, headers=auth_headers)
    assert create_res.status_code == status.HTTP_201_CREATED
    project = create_res.json()
    assert project["slug"] == "portfolio-api"
    assert len(project["skills"]) == 1
    assert project["skills"][0]["name"] == "FastAPI"

    # Doublon de slug -> 409
    dup_res = await client.post("/api/v1/projects", json=proj_payload, headers=auth_headers)
    assert dup_res.status_code == status.HTTP_409_CONFLICT

    # Filtre public par compétence
    list_res = await client.get("/api/v1/projects?skill=FastAPI&featured=true")
    assert list_res.status_code == status.HTTP_200_OK
    assert len(list_res.json()) == 1

    # Récupération par slug
    get_res = await client.get("/api/v1/projects/portfolio-api")
    assert get_res.status_code == status.HTTP_200_OK

    update_res = await client.patch(
        f"/api/v1/projects/{project['id']}",
        json={"description": "Updated project description."},
        headers=auth_headers,
    )
    assert update_res.status_code == status.HTTP_200_OK
    assert update_res.json()["description"] == "Updated project description."
    assert update_res.json()["skills"][0]["name"] == "FastAPI"

    clear_skills_res = await client.patch(
        f"/api/v1/projects/{project['id']}",
        json={"skill_ids": []},
        headers=auth_headers,
    )
    assert clear_skills_res.status_code == status.HTTP_200_OK
    assert clear_skills_res.json()["skills"] == []

    # Suppression
    del_res = await client.delete(f"/api/v1/projects/{project['id']}", headers=auth_headers)
    assert del_res.status_code == status.HTTP_204_NO_CONTENT
    assert (await client.get("/api/v1/projects/portfolio-api")).status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_project_rejects_invalid_experience_and_missing_ids(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.post(
        "/api/v1/projects",
        json={
            "name": "Invalid Link",
            "slug": "invalid-link",
            "description": "References a nonexistent experience.",
            "experience_id": 9999,
        },
        headers=auth_headers,
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND

    missing_update = await client.patch(
        "/api/v1/projects/9999",
        json={"name": "Missing"},
        headers=auth_headers,
    )
    assert missing_update.status_code == status.HTTP_404_NOT_FOUND

    missing_delete = await client.delete(
        "/api/v1/projects/9999", headers=auth_headers
    )
    assert missing_delete.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_project_update_rejects_duplicate_slug_and_invalid_experience(
    client: AsyncClient,
    auth_headers: dict,
):
    first = await client.post(
        "/api/v1/projects",
        json={
            "name": "First Project",
            "slug": "first-project",
            "description": "First project.",
        },
        headers=auth_headers,
    )
    second = await client.post(
        "/api/v1/projects",
        json={
            "name": "Second Project",
            "slug": "second-project",
            "description": "Second project.",
        },
        headers=auth_headers,
    )
    assert first.status_code == status.HTTP_201_CREATED
    assert second.status_code == status.HTTP_201_CREATED

    duplicate_slug = await client.patch(
        f"/api/v1/projects/{second.json()['id']}",
        json={"slug": "first-project"},
        headers=auth_headers,
    )
    assert duplicate_slug.status_code == status.HTTP_409_CONFLICT

    experience = await client.post(
        "/api/v1/experiences",
        json={
            "company_name": "Example Co",
            "role": "Developer",
            "start_date": "2020-01-01",
        },
        headers=auth_headers,
    )
    assert experience.status_code == status.HTTP_201_CREATED

    valid_experience = await client.patch(
        f"/api/v1/projects/{second.json()['id']}",
        json={"experience_id": experience.json()["id"]},
        headers=auth_headers,
    )
    assert valid_experience.status_code == status.HTTP_200_OK
    assert valid_experience.json()["experience_id"] == experience.json()["id"]

    invalid_experience = await client.patch(
        f"/api/v1/projects/{second.json()['id']}",
        json={"experience_id": 9999},
        headers=auth_headers,
    )
    assert invalid_experience.status_code == status.HTTP_404_NOT_FOUND