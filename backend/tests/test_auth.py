"""Auth API tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    """Test successful user registration."""
    response = await client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "Test1234!",
        "nickname": "TestUser",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 0
    assert data["data"]["email"] == "test@example.com"
    assert data["data"]["nickname"] == "TestUser"
    assert data["data"]["credits"] == 20
    assert "token" in data["data"]


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    """Test registration with duplicate email."""
    # First registration
    await client.post("/api/v1/auth/register", json={
        "email": "dup@example.com",
        "password": "Test1234!",
    })
    # Second registration with same email
    response = await client.post("/api/v1/auth/register", json={
        "email": "dup@example.com",
        "password": "Test5678!",
    })
    assert response.status_code == 40000 or response.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    """Test successful login."""
    # Register first
    await client.post("/api/v1/auth/register", json={
        "email": "login@example.com",
        "password": "Test1234!",
    })

    # Login
    response = await client.post("/api/v1/auth/login", json={
        "email": "login@example.com",
        "password": "Test1234!",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 0
    assert "token" in data["data"]
    assert data["data"]["user"]["email"] == "login@example.com"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    """Test login with wrong password."""
    await client.post("/api/v1/auth/register", json={
        "email": "wrong@example.com",
        "password": "Test1234!",
    })

    response = await client.post("/api/v1/auth/login", json={
        "email": "wrong@example.com",
        "password": "WrongPass!",
    })
    assert response.status_code == 40001


@pytest.mark.asyncio
async def test_get_me(client: AsyncClient):
    """Test getting current user info."""
    # Register
    reg = await client.post("/api/v1/auth/register", json={
        "email": "me@example.com",
        "password": "Test1234!",
    })
    token = reg.json()["data"]["token"]

    # Get me
    response = await client.get("/api/v1/auth/me", headers={
        "Authorization": f"Bearer {token}",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["email"] == "me@example.com"


@pytest.mark.asyncio
async def test_get_me_no_token(client: AsyncClient):
    """Test getting current user info without token."""
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 401
