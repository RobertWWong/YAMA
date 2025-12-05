"""
User profile API endpoints.

Implements user profile retrieval and management.

References:
- FastAPI Router: https://fastapi.tiangolo.com/tutorial/bigger-applications/#apirouter
- Dependency Injection: https://fastapi.tiangolo.com/tutorial/dependencies/
- Security: https://fastapi.tiangolo.com/tutorial/security/get-current-user/
"""
from fastapi import APIRouter, Depends

from app.db.models import User
from app.auth.dependencies import get_current_user
from app.schemas.auth import UserResponse

router = APIRouter()


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Retrieve authenticated user profile"
)
async def get_me(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Get current authenticated user profile.
    
    Args:
        current_user: Authenticated user from JWT token
    
    Returns:
        User profile (without password)
    
    Reference: https://fastapi.tiangolo.com/tutorial/security/get-current-user/
    """
    return UserResponse.model_validate(current_user)
