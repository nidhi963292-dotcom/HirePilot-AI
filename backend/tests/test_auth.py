from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_and_login_flow(client: AsyncClient):
    # Register new user
    reg_payload = {
        "email": "testuser@hirepilot.ai",
        "password": "Password123!",
        "full_name": "Test Candidate",
    }
    reg_res = await client.post("/auth/register", json=reg_payload)
    assert reg_res.status_code == 201
    token_data = reg_res.json()
    assert "access_token" in token_data
    token = token_data["access_token"]

    # Duplicate register should fail
    dup_res = await client.post("/auth/register", json=reg_payload)
    assert dup_res.status_code == 409

    # Login with correct password
    login_payload = {
        "email": "testuser@hirepilot.ai",
        "password": "Password123!",
    }
    login_res = await client.post("/auth/login", json=login_payload)
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()

    # Login with wrong password
    bad_login = {
        "email": "testuser@hirepilot.ai",
        "password": "WrongPassword999!",
    }
    bad_res = await client.post("/auth/login", json=bad_login)
    assert bad_res.status_code == 401

    # Protected me endpoint
    headers = {"Authorization": f"Bearer {token}"}
    me_res = await client.get("/auth/me", headers=headers)
    assert me_res.status_code == 200
    user_info = me_res.json()
    assert user_info["email"] == "testuser@hirepilot.ai"
    assert user_info["full_name"] == "Test Candidate"
