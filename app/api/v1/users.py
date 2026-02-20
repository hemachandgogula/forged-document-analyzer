"""User management endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_from_user, require_admin
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.audit_service import AuditService as Audit
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(require_admin)],
):
    """Create a new user (admin only)."""
    # Check if username or email already exists
    existing = await db.execute(
        select(User).where(
            (User.username == user_data.username) | (User.email == user_data.email)
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already exists",
        )

    user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        role=user_data.role,
        tenant_id=user_data.tenant_id,
        status="active",
        is_active=True,
    )
    user.set_password(user_data.password)

    db.add(user)
    await db.commit()
    await db.refresh(user)

    # Log user creation
    await Audit.create_log(
        db=db,
        action_type="user_create",
        actor_id=str(current_user.id),
        actor_email=current_user.email,
        actor_role=current_user.role,
        tenant_id=str(current_user.tenant_id),
        resource_type="user",
        resource_id=str(user.id),
        request_data=user_data.model_dump(exclude={"password"}),
        status_code=status.HTTP_201_CREATED,
    )

    return user


@router.get("/me", response_model=UserResponse)
async def get_my_user_info(
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Get current user information."""
    return current_user


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Get user by ID."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Update user."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    for field, value in user_data.model_dump(exclude_unset=True).items():
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)

    # Log user update
    await Audit.create_log(
        db=db,
        action_type="user_update",
        actor_id=str(current_user.id),
        actor_email=current_user.email,
        actor_role=current_user.role,
        tenant_id=str(current_user.tenant_id),
        resource_type="user",
        resource_id=user_id,
        request_data=user_data.model_dump(),
        status_code=status.HTTP_200_OK,
    )

    return user
