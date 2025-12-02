"""
Authentication utilities for password hashing and JWT token management.

References:
- Password Hashing (bcrypt): https://passlib.readthedocs.io/en/stable/lib/passlib.hash.bcrypt.html
- JWT Implementation: https://python-jose.readthedocs.io/en/latest/
- FastAPI Security: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
- OWASP Password Storage: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
- JWT Best Practices: https://datatracker.ietf.org/doc/html/rfc8725
"""
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt
from passlib.context import CryptContext
from app.config import settings

# Password hashing context
# Using bcrypt with default cost factor (12 rounds)
# Reference: https://passlib.readthedocs.io/en/stable/narr/quickstart.html
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Reference: https://passlib.readthedocs.io/en/stable/lib/passlib.hash.bcrypt.html
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    Reference: https://passlib.readthedocs.io/en/stable/lib/passlib.context.html#passlib.context.CryptContext.verify
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(user_id: str, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token.
    
    Args:
        user_id: User identifier to encode in token
        expires_delta: Token expiration time (default: 15 minutes)
    
    Returns:
        Encoded JWT token string
    
    Reference: https://python-jose.readthedocs.io/en/latest/jwt/index.html
    """
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    payload = {
        "sub": user_id,
        "exp": expire,
        "type": "access"
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(user_id: str) -> str:
    """
    Create a JWT refresh token (7 days expiry).
    
    Args:
        user_id: User identifier to encode in token
    
    Returns:
        Encoded JWT refresh token string
    
    Reference: https://datatracker.ietf.org/doc/html/rfc6749#section-1.5
    """
    expire = datetime.now(timezone.utc) + timedelta(days=7)
    payload = {
        "sub": user_id,
        "exp": expire,
        "type": "refresh"
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict:
    """
    Decode and validate a JWT token.
    
    Args:
        token: JWT token string
    
    Returns:
        Decoded token payload
    
    Raises:
        JWTError: If token is invalid or expired
    
    Reference: https://python-jose.readthedocs.io/en/latest/jwt/index.html#jose.jwt.decode
    """
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
