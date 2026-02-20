"""Tenant schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class TenantBase(BaseModel):
    """Base tenant schema."""

    name: str = Field(..., min_length=1, max_length=255)
    contact_email: Optional[EmailStr] = None
    max_users: int = Field(default=10, ge=1, le=1000)
    max_documents: int = Field(default=1000, ge=1, le=100000)


class TenantCreate(TenantBase):
    """Schema for creating a tenant."""

    slug: str = Field(..., min_length=1, max_length=100)


class TenantUpdate(TenantBase):
    """Schema for updating a tenant."""

    status: Optional[str] = None


class TenantResponse(TenantBase):
    """Schema for tenant response."""

    id: UUID
    slug: str
    status: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
