"""Tenant service for multi-tenancy operations."""

from typing import Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tenant import Tenant, TenantStatus
from app.schemas.tenant import TenantCreate, TenantUpdate


class TenantService:
    """Service for tenant management operations."""

    @staticmethod
    async def get_tenant_by_id(db: AsyncSession, tenant_id: str) -> Optional[Tenant]:
        """Get tenant by ID."""
        result = await db.execute(select(Tenant).where(Tenant.id == tenant_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_tenant_by_slug(db: AsyncSession, slug: str) -> Optional[Tenant]:
        """Get tenant by slug."""
        result = await db.execute(select(Tenant).where(Tenant.slug == slug))
        return result.scalar_one_or_none()

    @staticmethod
    async def create_tenant(db: AsyncSession, tenant_data: TenantCreate) -> Tenant:
        """Create a new tenant."""
        # Check if slug already exists
        existing = await TenantService.get_tenant_by_slug(db, tenant_data.slug)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tenant with this slug already exists",
            )

        tenant = Tenant(
            name=tenant_data.name,
            slug=tenant_data.slug,
            contact_email=tenant_data.contact_email,
            max_users=tenant_data.max_users,
            max_documents=tenant_data.max_documents,
            status=TenantStatus.ACTIVE,
        )

        db.add(tenant)
        await db.commit()
        await db.refresh(tenant)
        return tenant

    @staticmethod
    async def update_tenant(
        db: AsyncSession, tenant_id: str, tenant_data: TenantUpdate
    ) -> Optional[Tenant]:
        """Update an existing tenant."""
        tenant = await TenantService.get_tenant_by_id(db, tenant_id)
        if not tenant:
            return None

        for field, value in tenant_data.model_dump(exclude_unset=True).items():
            setattr(tenant, field, value)

        await db.commit()
        await db.refresh(tenant)
        return tenant

    @staticmethod
    async def verify_tenant_access(db: AsyncSession, tenant_id: str) -> bool:
        """Verify tenant exists and is active."""
        tenant = await TenantService.get_tenant_by_id(db, tenant_id)
        if not tenant or not tenant.is_active:
            return False
        return True

    @staticmethod
    async def get_tenant_document_count(db: AsyncSession, tenant_id: str) -> int:
        """Get the number of documents for a tenant."""
        from app.models.document import Document

        result = await db.execute(
            select(Document).where(Document.tenant_id == tenant_id)
        )
        return len(result.all())

    @staticmethod
    async def get_tenant_user_count(db: AsyncSession, tenant_id: str) -> int:
        """Get the number of users for a tenant."""
        from app.models.user import User

        result = await db.execute(select(User).where(User.tenant_id == tenant_id))
        return len(result.all())

    @staticmethod
    async def can_tenant_upload_document(db: AsyncSession, tenant_id: str) -> bool:
        """Check if tenant can upload more documents."""
        tenant = await TenantService.get_tenant_by_id(db, tenant_id)
        if not tenant:
            return False

        doc_count = await TenantService.get_tenant_document_count(db, tenant_id)
        return doc_count < tenant.max_documents
