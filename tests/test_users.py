import pytest
from httpx import AsyncClient
from app.core.config import settings

@pytest.mark.asyncio
async def test_update_user_password(client: AsyncClient):
    # 1. Register
    email = "testupdate@example.com"
    password = "password123"
    response = await client.post(
        f"{settings.API_V1_STR}/auth/register",
        json={"email": email, "password": password, "full_name": "Test User"}
    )
    assert response.status_code == 200
    
    # 2. Login
    login_data = {
        "username": email,
        "password": password
    }
    response = await client.post(f"{settings.API_V1_STR}/auth/login", data=login_data)
    assert response.status_code == 200
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Update password
    new_password = "newpassword456"
    update_data = {"password": new_password}
    response = await client.patch(
        f"{settings.API_V1_STR}/users/me",
        headers=headers,
        json=update_data
    )
    assert response.status_code == 200
    assert response.json()["email"] == email

    # 4. Login with OLD password (should fail)
    response = await client.post(
        f"{settings.API_V1_STR}/auth/login", 
        data={"username": email, "password": password}
    )
    assert response.status_code == 400

    # 5. Login with NEW password (should succeed)
    response = await client.post(
        f"{settings.API_V1_STR}/auth/login", 
        data={"username": email, "password": new_password}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
