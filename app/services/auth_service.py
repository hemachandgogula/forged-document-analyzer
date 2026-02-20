"""Authentication service."""

from typing import Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.models.user import User, UserRole
from app.schemas.user import Token, TokenData


class AuthService:
    """Service for authentication operations."""

    @staticmethod
    async def authenticate_user(
        db: AsyncSession, username: str, password: str
    ) -> Optional[User]:
        """Authenticate a user by username and password."""
        result = await db.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()

        if not user or not verify_password(password, user.hashed_password):
            return None

        if not user.is_active or user.status != "active":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is not active",
            )

        return user

    @staticmethod
    def create_tokens(user: User) -> Token:
        """Create access and refresh tokens for a user."""
        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "username": user.username,
                "tenant_id": str(user.tenant_id),
                "role": user.role,
            }
        )
        refresh_token = create_refresh_token(
            data={"sub": str(user.id), "username": user.username}
        )

        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=1800,  # 30 minutes
        )

    @staticmethod
    def verify_token(token: str) -> TokenData:
        """Verify and decode a JWT token."""
        payload = decode_token(token)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user_id: Optional[str] = payload.get("sub")
        username: Optional[str] = payload.get("username")
        tenant_id: Optional[str] = payload.get("tenant_id")
        role: Optional[str] = payload.get("role")

        if not user_id or not username:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )

        return TokenData(
            user_id=UUID(user_id) if user_id else None,
            username=username,
            tenant_id=tenant_id,
            role=role,
        )

    @staticmethod
    def require_role(required_role: UserRole) -> bool:
        """Check if user has required role."""
        role_hierarchy = {
            UserRole.VIEWER: 1,
            UserRole.ANALYST: 2,
            UserRole.ADMIN: 3,
        }

        def check(user_role: str) -> bool:
            return role_hierarchy.get(UserRole(user_role), 0) >= role_hierarchy.get(
                required_role, 0
            )

        return check
