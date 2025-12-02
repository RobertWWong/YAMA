"""
Authentication module for YAMA.

Current: Self-managed JWT authentication
Future: Firebase Auth integration (Phase 2)
"""
from app.auth.jwt_auth import JWTAuthService
from app.auth.firebase_auth import FirebaseAuthService
from app.auth.dependencies import get_current_user, get_current_active_user
from app.auth.security_password_jwt import hash_password, verify_password, create_access_token, create_refresh_token

__all__ = [
    "JWTAuthService",
    "FirebaseAuthService",
    "get_current_user",
    "get_current_active_user",
    "hash_password",
    "verify_password",
    "create_access_token",
    "create_refresh_token",
]
