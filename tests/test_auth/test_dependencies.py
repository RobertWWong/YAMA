"""
Tests for authentication dependencies.
"""
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from app.auth.dependencies import get_current_user, get_current_active_user
from app.auth.jwt_auth import JWTAuthService
from app.db.models import User


class TestGetCurrentUser:
    """Test get_current_user dependency."""
    
    @pytest.mark.asyncio
    async def test_valid_token(self, db_session):
        """Test get_current_user with valid access token."""
        # Create user
        user = await JWTAuthService.register_user(
            "user@example.com", "password123", "Test User", db_session
        )
        
        # Generate tokens
        tokens = JWTAuthService.generate_tokens(user.firebase_uid)
        
        # Create credentials object (simulates Authorization: Bearer <token>)
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=tokens["access_token"]
        )
        
        # Call dependency
        current_user = await get_current_user(credentials, db_session)
        
        assert current_user.firebase_uid == user.firebase_uid
        assert current_user.email == "user@example.com"
    
    @pytest.mark.asyncio
    async def test_invalid_token(self, db_session):
        """Test get_current_user with invalid token."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="invalid.token.here"
        )
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(credentials, db_session)
        
        assert exc_info.value.status_code == 401
        assert "Could not validate credentials" in exc_info.value.detail
    
    @pytest.mark.asyncio
    async def test_refresh_token_rejected(self, db_session):
        """Test get_current_user rejects refresh tokens."""
        user = await JWTAuthService.register_user(
            "user@example.com", "password123", "Test User", db_session
        )
        
        tokens = JWTAuthService.generate_tokens(user.firebase_uid)
        
        # Try to use refresh token instead of access token
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=tokens["refresh_token"]
        )
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(credentials, db_session)
        
        assert exc_info.value.status_code == 401
    
    @pytest.mark.asyncio
    async def test_nonexistent_user(self, db_session):
        """Test get_current_user with token for nonexistent user."""
        # Generate token for user that doesn't exist
        tokens = JWTAuthService.generate_tokens("nonexistent-user-id")
        
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=tokens["access_token"]
        )
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(credentials, db_session)
        
        assert exc_info.value.status_code == 401
    
    @pytest.mark.asyncio
    async def test_inactive_user(self, db_session):
        """Test get_current_user with inactive user."""
        user = await JWTAuthService.register_user(
            "user@example.com", "password123", "Test User", db_session
        )
        
        # Deactivate user
        user.is_active = False
        await db_session.commit()
        
        tokens = JWTAuthService.generate_tokens(user.firebase_uid)
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=tokens["access_token"]
        )
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(credentials, db_session)
        
        assert exc_info.value.status_code == 403
        assert "inactive" in exc_info.value.detail.lower()


class TestGetCurrentActiveUser:
    """Test get_current_active_user dependency."""
    
    @pytest.mark.asyncio
    async def test_active_user(self, db_session):
        """Test get_current_active_user with active user."""
        user = await JWTAuthService.register_user(
            "user@example.com", "password123", "Test User", db_session
        )
        
        # Call dependency (simulates Depends(get_current_user))
        active_user = await get_current_active_user(user)
        
        assert active_user.firebase_uid == user.firebase_uid
        assert active_user.is_active is True
    
    @pytest.mark.asyncio
    async def test_inactive_user(self, db_session):
        """Test get_current_active_user with inactive user."""
        user = await JWTAuthService.register_user(
            "user@example.com", "password123", "Test User", db_session
        )
        
        user.is_active = False
        await db_session.commit()
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_active_user(user)
        
        assert exc_info.value.status_code == 403
        assert "Inactive user" in exc_info.value.detail
