"""
End-to-end auth flow tests.

Requires running server: mise exec -- uvicorn app.main:app --reload

Run with: pytest tests/e2e/test_auth_flow.py -v

References:
- pytest-asyncio: https://pytest-asyncio.readthedocs.io/
- httpx AsyncClient: https://www.python-httpx.org/async/
"""
import pytest
import httpx
from uuid import uuid4


@pytest.mark.asyncio
async def test_auth_flow_complete():
    """Test complete auth flow: register → login → profile → refresh → invalid token."""
    
    base_url = "http://localhost:8000"
    test_email = f"test_{uuid4().hex[:8]}@example.com"
    test_password = "SecurePassword123!"
    test_display_name = "Test User"
    
    async with httpx.AsyncClient(base_url=base_url) as client:
        # 1. Register
        register_response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": test_email,
                "password": test_password,
                "display_name": test_display_name
            }
        )
        assert register_response.status_code == 201
        user_data = register_response.json()
        assert user_data["email"] == test_email
        assert user_data["display_name"] == test_display_name
        assert "firebase_uid" in user_data
        
        # 2. Login
        login_response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": test_email,
                "password": test_password
            }
        )
        assert login_response.status_code == 200
        tokens = login_response.json()
        assert "access_token" in tokens
        assert "refresh_token" in tokens
        assert tokens["token_type"] == "bearer"
        
        access_token = tokens["access_token"]
        refresh_token = tokens["refresh_token"]
        
        # 3. Get profile
        me_response = await client.get(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        assert me_response.status_code == 200
        user_profile = me_response.json()
        assert user_profile["email"] == test_email
        assert user_profile["is_active"] is True
        
        # 4. Refresh token
        refresh_response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token}
        )
        assert refresh_response.status_code == 200
        new_tokens = refresh_response.json()
        assert "access_token" in new_tokens
        assert "refresh_token" in new_tokens
        
        # 5. Invalid token
        invalid_response = await client.get(
            "/api/v1/users/me",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert invalid_response.status_code == 401


@pytest.mark.asyncio
async def test_register_duplicate_email():
    """Test registration with duplicate email fails."""
    
    base_url = "http://localhost:8000"
    test_email = f"test_{uuid4().hex[:8]}@example.com"
    
    async with httpx.AsyncClient(base_url=base_url) as client:
        # Register first time
        response1 = await client.post(
            "/api/v1/auth/register",
            json={
                "email": test_email,
                "password": "Password123!",
                "display_name": "User One"
            }
        )
        assert response1.status_code == 201
        
        # Register same email again
        response2 = await client.post(
            "/api/v1/auth/register",
            json={
                "email": test_email,
                "password": "Password456!",
                "display_name": "User Two"
            }
        )
        assert response2.status_code == 400


@pytest.mark.asyncio
async def test_login_invalid_credentials():
    """Test login with invalid credentials fails."""
    
    base_url = "http://localhost:8000"
    
    async with httpx.AsyncClient(base_url=base_url) as client:
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "WrongPassword123!"
            }
        )
        assert response.status_code == 401
