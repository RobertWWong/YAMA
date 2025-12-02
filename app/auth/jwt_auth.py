"""
Self-managed JWT authentication service.

Handles user registration, login, token refresh, and logout.
"""
from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from app.db.models import User
from app.auth.security_password_jwt import hash_password, verify_password, create_access_token, create_refresh_token


class JWTAuthService:
    """Service for JWT-based authentication operations."""
    
    @staticmethod
    async def register_user(
        email: str,
        password: str,
        display_name: str,
        db: AsyncSession
    ) -> User:
        """
        Register a new user with email/password.
        
        Args:
            email: User email address
            password: Plain text password
            display_name: User's display name
            db: Database session
        
        Returns:
            Created user object
        
        Raises:
            HTTPException: If email already exists
        """
        # Check if email already exists
        result = await db.execute(select(User.email).where(User.email == email))
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create user
        user = User(
            firebase_uid=str(uuid4()),  # Generate UUID for user_id
            email=email,
            password_hash=hash_password(password),
            display_name=display_name,
            is_active=True,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        
        db.add(user)
        await db.commit()
        await db.refresh(user)
        
        return user
    
    @staticmethod
    async def authenticate_user(
        email: str,
        password: str,
        db: AsyncSession
    ) -> User:
        """
        Authenticate user with email/password.
        
        Args:
            email: User email
            password: Plain text password
            db: Database session
        
        Returns:
            Authenticated user
        
        Raises:
            HTTPException: If credentials are invalid
        """
        result = await db.execute(
            select(User.email, User.password_hash, User.is_active)
            .where(User.email == email)
        )
        user = result.first()
        
        if not user or not user.password_hash:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        
        if not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        # Update last_seen_at and fetch full user object
        result = await db.execute(select(User).where(User.email == email))
        full_user = result.scalar_one()
        full_user.last_seen_at = datetime.now(timezone.utc)
        await db.commit()
        
        return full_user
    
    @staticmethod
    def generate_tokens(user_id: str) -> dict:
        """
        Generate access and refresh tokens for user.
        
        Args:
            user_id: User identifier
        
        Returns:
            Dict with access_token and refresh_token
        """
        return {
            "access_token": create_access_token(user_id),
            "refresh_token": create_refresh_token(user_id),
            "token_type": "bearer"
        }
