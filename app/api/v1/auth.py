"""Authentication endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.database import get_db as get_db_dependency
from app.models.user import User
from app.schemas.user import Token, UserLogin, UserResponse
from app.services.audit_service import AuditService
from app.services.audit_service import AuditService as Audit
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/login", response_model=Token, status_code=status.HTTP_200_OK)
async def login(
    user_credentials: UserLogin,
    db: AsyncSession = Depends(get_db),
):
    """Authenticate user and return tokens."""
    user = await AuthService.authenticate_user(
        db, user_credentials.username, user_credentials.password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    tokens = AuthService.create_tokens(user)

    # Log login action
    await Audit.create_log(
        db=db,
        action_type="user_login",
        actor_id=str(user.id),
        actor_email=user.email,
        actor_role=user.role,
        tenant_id=str(user.tenant_id),
        resource_type="user",
        resource_id=str(user.id),
        status_code=status.HTTP_200_OK,
    )

    return tokens


@router.get("/me", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def get_current_user_info(
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Get current user information."""
    return current_user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
):
    """Logout current user."""
    # Log logout action
    await Audit.create_log(
        db=db,
        action_type="user_logout",
        actor_id=str(current_user.id),
        actor_email=current_user.email,
        actor_role=current_user.role,
        tenant_id=str(current_user.tenant_id),
        resource_type="user",
        resource_id=str(current_user.id),
        status_code=status.HTTP_204_NO_CONTENT,
    )

    return None
