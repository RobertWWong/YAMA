"""
Tests for authentication utilities (password hashing and JWT tokens).
"""
import pytest
from datetime import timedelta
from jose import jwt, JWTError
from app.auth.security_password_jwt import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token
)
from app.config import settings


class TestPasswordHashing:
    """Test password hashing and verification."""
    
    def test_hash_password(self):
        """Test password hashing produces different hash each time."""
        password = "SecurePassword123!"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        
        assert hash1 != password
        assert hash2 != password
        assert hash1 != hash2  # bcrypt uses random salt
    
    def test_verify_password_success(self):
        """Test password verification with correct password."""
        password = "SecurePassword123!"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_password_failure(self):
        """Test password verification with incorrect password."""
        password = "SecurePassword123!"
        hashed = hash_password(password)
        
        assert verify_password("WrongPassword", hashed) is False
    
    def test_verify_password_empty(self):
        """Test password verification with empty password."""
        hashed = hash_password("password")
        
        assert verify_password("", hashed) is False


class TestAccessToken:
    """Test JWT access token creation and decoding."""
    
    def test_create_access_token(self):
        """Test access token creation with default expiry."""
        user_id = "test-user-123"
        token = create_access_token(user_id)
        
        assert token is not None
        assert isinstance(token, str)
        
        payload = decode_token(token)
        assert payload["sub"] == user_id
        assert payload["type"] == "access"
        assert "exp" in payload
    
    def test_create_access_token_custom_expiry(self):
        """Test access token creation with custom expiry."""
        user_id = "test-user-123"
        expires_delta = timedelta(minutes=5)
        token = create_access_token(user_id, expires_delta)
        
        payload = decode_token(token)
        assert payload["sub"] == user_id
        assert payload["type"] == "access"
    
    def test_decode_token_valid(self):
        """Test decoding valid token."""
        user_id = "test-user-123"
        token = create_access_token(user_id)
        print()
        print(token)
        
        payload = decode_token(token)
        print(payload)
        assert payload["sub"] == user_id
        assert payload["type"] == "access"
    
    def test_decode_token_invalid(self):
        """Test decoding invalid token raises error."""
        with pytest.raises(JWTError):
            decode_token("invalid.token.here")
    
    def test_decode_token_expired(self):
        """Test decoding expired token raises error."""
        user_id = "test-user-123"
        token = create_access_token(user_id, expires_delta=timedelta(seconds=-1))
        
        with pytest.raises(JWTError):
            decode_token(token)


class TestRefreshToken:
    """Test JWT refresh token creation."""
    
    def test_create_refresh_token(self):
        """Test refresh token creation."""
        user_id = "test-user-123"
        token = create_refresh_token(user_id)
        
        assert token is not None
        assert isinstance(token, str)
        
        payload = decode_token(token)
        assert payload["sub"] == user_id
        assert payload["type"] == "refresh"
        assert "exp" in payload
    
    def test_refresh_token_different_from_access(self):
        """Test refresh token is different from access token."""
        user_id = "test-user-123"
        access_token = create_access_token(user_id)
        refresh_token = create_refresh_token(user_id)
        
        assert access_token != refresh_token
        
        access_payload = decode_token(access_token)
        refresh_payload = decode_token(refresh_token)
        
        assert access_payload["type"] == "access"
        assert refresh_payload["type"] == "refresh"
