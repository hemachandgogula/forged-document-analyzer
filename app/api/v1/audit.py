"""Audit log endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_from_user, require_admin
from app.models.user import User
from app.schemas.audit_log import AuditLogListResponse, AuditLogResponse
from app.services.audit_service import AuditService

router = APIRouter()


@router.get("/", response_model=AuditLogListResponse)
async def list_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    action_type: str | None = Query(None, description="Filter by action type"),
    user_id: str | None = Query(None, description="Filter by user ID"),
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(get_current_user)],
    tenant_id: Annotated[str, Depends(get_tenant_from_user)],
):
    """List audit logs for the current tenant."""
    logs, total = await AuditService.get_logs_by_tenant(
        db=db,
        tenant_id=tenant_id,
        skip=skip,
        limit=limit,
        action_type=action_type,
        user_id=user_id,
    )

    total_pages = (total + limit - 1) // limit

    return AuditLogListResponse(
        items=logs,
        total=total,
        page=skip // limit + 1,
        page_size=limit,
        total_pages=total_pages,
    )


@router.get("/document/{document_id}", response_model=AuditLogListResponse)
async def get_document_audit_logs(
    document_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(get_current_user)],
    tenant_id: Annotated[str, Depends(get_tenant_from_user)],
):
    """Get audit logs for a specific document."""
    logs, total = await AuditService.get_logs_by_document(
        db=db,
        document_id=document_id,
        skip=skip,
        limit=limit,
    )

    total_pages = (total + limit - 1) // limit

    return AuditLogListResponse(
        items=logs,
        total=total,
        page=skip // limit + 1,
        page_size=limit,
        total_pages=total_pages,
    )


@router.get("/user/{user_id}", response_model=AuditLogListResponse)
async def get_user_audit_logs(
    user_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(get_current_user)],
    tenant_id: Annotated[str, Depends(get_tenant_from_user)],
):
    """Get audit logs for a specific user."""
    logs, total = await AuditService.get_logs_by_user(
        db=db,
        user_id=user_id,
        skip=skip,
        limit=limit,
    )

    total_pages = (total + limit - 1) // limit

    return AuditLogListResponse(
        items=logs,
        total=total,
        page=skip // limit + 1,
        page_size=limit,
        total_pages=total_pages,
    )


@router.delete("/cleanup", status_code=200)
async def cleanup_old_audit_logs(
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(require_admin)],
):
    """Clean up old audit logs (admin only)."""
    deleted_count = await AuditService.cleanup_old_logs(db)
    return {"message": f"Deleted {deleted_count} old audit logs"}
