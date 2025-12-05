"""
Authentication API endpoints.

Implements user registration, login, token refresh, and profile retrieval.

References:
- FastAPI Router: https://fastapi.tiangolo.com/tutorial/bigger-applications/#apirouter
- Dependency Injection: https://fastapi.tiangolo.com/tutorial/dependencies/
- Status Codes: https://fastapi.tiangolo.com/tutorial/response-status-code/
- Error Handling: https://fastapi.tiangolo.com/tutorial/handling-errors/
- OAuth2 Password Flow: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
- OWASP Auth Guide: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError

from app.db.base import get_db
from app.db.models import User
from app.auth.jwt_auth import JWTAuthService
from app.auth.dependencies import get_current_user
from app.auth.security_password_jwt import decode_token
from app.schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    RefreshTokenRequest,
    TokenResponse,
    UserResponse
)

router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="Create a new user account with email and password"
)
async def register(
    request: UserRegisterRequest,
    db: AsyncSession = Depends(get_db)
) -> UserResponse:
    """
    Register a new user.
    
    Args:
        request: User registration data (email, password, display_name)
        db: Database session
    
    Returns:
        Created user profile (without password)
    
    Raises:
        HTTPException 400: Email already registered
    
    Reference: https://fastapi.tiangolo.com/tutorial/response-model/#response_model
    """
    user = await JWTAuthService.register_user(
        email=request.email,
        password=request.password,
        display_name=request.display_name,
        db=db
    )
    return UserResponse.model_validate(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="User login",
    description="Authenticate user and return access/refresh tokens"
)
async def login(
    request: UserLoginRequest,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Authenticate user and generate tokens.
    
    Args:
        request: Login credentials (email, password)
        db: Database session
    
    Returns:
        Access token and refresh token
    
    Raises:
        HTTPException 401: Invalid credentials
        HTTPException 403: Account inactive
    
    Reference: https://datatracker.ietf.org/doc/html/rfc6749#section-4.3
    """
    user = await JWTAuthService.authenticate_user(
        email=request.email,
        password=request.password,
        db=db
    )
    
    tokens = JWTAuthService.generate_tokens(user.firebase_uid)
    return TokenResponse(**tokens)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
    description="Exchange refresh token for new access token"
)
async def refresh_token(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Refresh access token using refresh token.
    
    Args:
        request: Refresh token
        db: Database session
    
    Returns:
        New access token and refresh token
    
    Raises:
        HTTPException 401: Invalid or expired refresh token
    
    Reference: https://datatracker.ietf.org/doc/html/rfc6749#section-6
    """
    try:
        payload = decode_token(request.refresh_token)
        user_id: str = payload.get("sub")
        token_type: str = payload.get("type")
        
        if user_id is None or token_type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )
    
    # Generate new token pair
    tokens = JWTAuthService.generate_tokens(user_id)
    return TokenResponse(**tokens)



