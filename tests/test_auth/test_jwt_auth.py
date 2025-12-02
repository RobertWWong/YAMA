"""
Tests for JWTAuthService.
"""
import pytest
from fastapi import HTTPException
from app.auth.jwt_auth import JWTAuthService
from app.db.models import User


class TestRegisterUser:
    """Test user registration."""
    
    @pytest.mark.asyncio
    async def test_register_user_success(self, db_session):
        """Test successful user registration."""
        email = "newuser@example.com"
        password = "SecurePass123!"
        display_name = "New User"
        
        user = await JWTAuthService.register_user(email, password, display_name, db_session)
        
        assert user.email == email
        assert user.display_name == display_name
        assert user.password_hash is not None
        assert user.password_hash != password
        assert user.is_active is True
        assert user.firebase_uid is not None
    
    @pytest.mark.asyncio
    async def test_register_user_duplicate_email(self, db_session):
        """Test registration with existing email fails."""
        email = "duplicate@example.com"
        password = "SecurePass123!"
        display_name = "User One"
        
        await JWTAuthService.register_user(email, password, display_name, db_session)
        
        with pytest.raises(HTTPException) as exc_info:
            await JWTAuthService.register_user(email, password, "User Two", db_session)
        
        assert exc_info.value.status_code == 400
        assert "already registered" in exc_info.value.detail


class TestAuthenticateUser:
    """Test user authentication."""
    
    @pytest.mark.asyncio
    async def test_authenticate_user_success(self, db_session):
        """Test successful authentication."""
        email = "auth@example.com"
        password = "SecurePass123!"
        display_name = "Auth User"
        
        await JWTAuthService.register_user(email, password, display_name, db_session)
        
        user = await JWTAuthService.authenticate_user(email, password, db_session)
        
        assert user.email == email
        assert user.display_name == display_name
        assert user.last_seen_at is not None
    
    @pytest.mark.asyncio
    async def test_authenticate_user_wrong_password(self, db_session):
        """Test authentication with wrong password fails."""
        email = "wrongpass@example.com"
        password = "SecurePass123!"
        display_name = "User"
        
        await JWTAuthService.register_user(email, password, display_name, db_session)
        
        with pytest.raises(HTTPException) as exc_info:
            await JWTAuthService.authenticate_user(email, "WrongPassword", db_session)
        
        assert exc_info.value.status_code == 401
        assert "Incorrect email or password" in exc_info.value.detail
    
    @pytest.mark.asyncio
    async def test_authenticate_user_nonexistent_email(self, db_session):
        """Test authentication with nonexistent email fails."""
        with pytest.raises(HTTPException) as exc_info:
            await JWTAuthService.authenticate_user("nonexistent@example.com", "password", db_session)
        
        assert exc_info.value.status_code == 401
        assert "Incorrect email or password" in exc_info.value.detail
    
    @pytest.mark.asyncio
    async def test_authenticate_user_inactive_account(self, db_session):
        """Test authentication with inactive account fails."""
        email = "inactive@example.com"
        password = "SecurePass123!"
        display_name = "Inactive User"
        
        user = await JWTAuthService.register_user(email, password, display_name, db_session)
        user.is_active = False
        await db_session.commit()
        
        with pytest.raises(HTTPException) as exc_info:
            await JWTAuthService.authenticate_user(email, password, db_session)
        
        assert exc_info.value.status_code == 403
        assert "inactive" in exc_info.value.detail


class TestGenerateTokens:
    """Test token generation."""
    
    def test_generate_tokens(self):
        """Test token generation returns access and refresh tokens."""
        user_id = "test-user-123"
        
        tokens = JWTAuthService.generate_tokens(user_id)
        
        assert "access_token" in tokens
        assert "refresh_token" in tokens
        assert "token_type" in tokens
        assert tokens["token_type"] == "bearer"
        assert tokens["access_token"] != tokens["refresh_token"]
