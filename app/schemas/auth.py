"""
Pydantic schemas for authentication requests and responses.

References:
- Pydantic V2 Models: https://docs.pydantic.dev/latest/concepts/models/
- Email Validation: https://docs.pydantic.dev/latest/api/networks/#pydantic.networks.EmailStr
- Field Validation: https://docs.pydantic.dev/latest/concepts/fields/
- Response Models: https://fastapi.tiangolo.com/tutorial/response-model/
- Security Best Practices: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
"""
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime


class UserRegisterRequest(BaseModel):
    """
    User registration request schema.
    
    Reference: https://docs.pydantic.dev/latest/concepts/models/#basic-model-usage
    """
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, max_length=128, description="User password (min 8 chars)")
    display_name: str = Field(..., min_length=1, max_length=100, description="User display name")


class UserLoginRequest(BaseModel):
    """
    User login request schema.
    
    Reference: https://fastapi.tiangolo.com/tutorial/body/#request-body
    """
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class RefreshTokenRequest(BaseModel):
    """
    Refresh token request schema.
    
    Reference: https://datatracker.ietf.org/doc/html/rfc6749#section-6
    """
    refresh_token: str = Field(..., description="JWT refresh token")


class TokenResponse(BaseModel):
    """
    Token response schema.
    
    Reference: https://datatracker.ietf.org/doc/html/rfc6749#section-5.1
    """
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type (always 'bearer')")


class UserResponse(BaseModel):
    """
    User profile response schema.
    
    SECURITY: Never expose password_hash in responses.
    Reference: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html#authentication-and-error-messages
    """
    model_config = ConfigDict(from_attributes=True)
    
    firebase_uid: str = Field(..., description="User unique identifier")
    email: str = Field(..., description="User email address")
    display_name: str = Field(..., description="User display name")
    phone_number: str | None = Field(None, description="User phone number")
    avatar_url: str | None = Field(None, description="User avatar URL")
    status_message: str | None = Field(None, description="User status message")
    is_active: bool = Field(..., description="Account active status")
    created_at: datetime = Field(..., description="Account creation timestamp")
    last_seen_at: datetime | None = Field(None, description="Last seen timestamp")
