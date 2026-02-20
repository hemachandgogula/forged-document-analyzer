"""Tenant management endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    get_current_user,
    get_db,
    require_admin,
)
from app.models.user import User
from app.schemas.tenant import TenantCreate, TenantResponse, TenantUpdate
from app.services.audit_service import AuditService as Audit
from app.services.tenant_service import TenantService

router = APIRouter()


@router.post("/", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
async def create_tenant(
    tenant_data: TenantCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(require_admin)],
):
    """Create a new tenant (admin only)."""
    try:
        tenant = await TenantService.create_tenant(db, tenant_data)

        # Log tenant creation
        await Audit.create_log(
            db=db,
            action_type="tenant_create",
            actor_id=str(current_user.id),
            actor_email=current_user.email,
            actor_role=current_user.role,
            tenant_id=str(current_user.tenant_id),
            resource_type="tenant",
            resource_id=str(tenant.id),
            request_data=tenant_data.model_dump(),
            status_code=status.HTTP_201_CREATED,
        )

        return tenant
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create tenant: {str(e)}",
        )


@router.get("/{tenant_id}", response_model=TenantResponse)
async def get_tenant(
    tenant_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Get tenant by ID."""
    tenant = await TenantService.get_tenant_by_id(db, tenant_id)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found",
        )

    return tenant


@router.put("/{tenant_id}", response_model=TenantResponse)
async def update_tenant(
    tenant_id: str,
    tenant_data: TenantUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(require_admin)],
):
    """Update tenant (admin only)."""
    tenant = await TenantService.update_tenant(db, tenant_id, tenant_data)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found",
        )

    # Log tenant update
    await Audit.create_log(
        db=db,
        action_type="tenant_update",
        actor_id=str(current_user.id),
        actor_email=current_user.email,
        actor_role=current_user.role,
        tenant_id=str(current_user.tenant_id),
        resource_type="tenant",
        resource_id=tenant_id,
        request_data=tenant_data.model_dump(),
        status_code=status.HTTP_200_OK,
    )

    return tenant
