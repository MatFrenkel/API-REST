import pytest
from httpx import AsyncClient
from app.core.config import settings

@pytest.mark.asyncio
async def test_create_project(client: AsyncClient):
    # Register and Login
    await client.post(
        f"{settings.API_V1_STR}/auth/register",
        json={"email": "proj@test.com", "password": "pass", "full_name": "P User"}
    )
    login_res = await client.post(
        f"{settings.API_V1_STR}/auth/login",
        data={"username": "proj@test.com", "password": "pass"}
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create Project
    res = await client.post(
        f"{settings.API_V1_STR}/projects/",
        json={"title": "New Project", "description": "Desc"},
        headers=headers
    )
    assert res.status_code == 201
    data = res.json()
    assert data["title"] == "New Project"
    assert data["owner_id"] is not None

@pytest.mark.asyncio
async def test_read_projects(client: AsyncClient):
    # Register/Login
    await client.post(
        f"{settings.API_V1_STR}/auth/register",
        json={"email": "proj2@test.com", "password": "pass", "full_name": "P User 2"}
    )
    login_res = await client.post(
        f"{settings.API_V1_STR}/auth/login",
        data={"username": "proj2@test.com", "password": "pass"}
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create one
    await client.post(
        f"{settings.API_V1_STR}/projects/",
        json={"title": "My Proj", "description": "D"},
        headers=headers
    )

    # List
    res = await client.get(f"{settings.API_V1_STR}/projects/", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 1
    assert data[0]["title"] == "My Proj"
