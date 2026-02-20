"""Audit logging service."""

from typing import Any, Dict, Optional

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.audit_log import AuditLog, ActionType
from app.schemas.audit_log import AuditLogResponse


class AuditService:
    """Service for audit logging operations."""

    @staticmethod
    async def create_log(
        db: AsyncSession,
        action_type: ActionType,
        actor_id: str,
        actor_email: str,
        actor_role: str,
        tenant_id: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        document_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        request_data: Optional[Dict[str, Any]] = None,
        response_data: Optional[Dict[str, Any]] = None,
        status_code: Optional[int] = None,
        error_message: Optional[str] = None,
    ) -> AuditLog:
        """Create an audit log entry."""
        if not settings.audit_log_enabled:
            return None

        log = AuditLog(
            action_type=action_type,
            actor_id=actor_id,
            actor_email=actor_email,
            actor_role=actor_role,
            tenant_id=tenant_id,
            resource_type=resource_type,
            resource_id=resource_id,
            document_id=document_id,
            ip_address=ip_address,
            user_agent=user_agent,
            request_data=request_data,
            response_data=response_data,
            status_code=status_code,
            error_message=error_message,
        )

        db.add(log)
        await db.commit()
        await db.refresh(log)
        return log

    @staticmethod
    async def get_logs_by_tenant(
        db: AsyncSession,
        tenant_id: str,
        skip: int = 0,
        limit: int = 100,
        action_type: Optional[ActionType] = None,
        user_id: Optional[str] = None,
    ) -> tuple[list[AuditLog], int]:
        """Get audit logs for a tenant with pagination."""
        query = select(AuditLog).where(AuditLog.tenant_id == tenant_id)

        if action_type:
            query = query.where(AuditLog.action_type == action_type)

        if user_id:
            query = query.where(AuditLog.actor_id == user_id)

        # Get total count
        count_query = select(AuditLog).where(AuditLog.tenant_id == tenant_id)
        if action_type:
            count_query = count_query.where(AuditLog.action_type == action_type)
        if user_id:
            count_query = count_query.where(AuditLog.actor_id == user_id)

        count_result = await db.execute(count_query)
        total = len(count_result.all())

        # Get paginated results
        query = query.order_by(AuditLog.created_at.desc()).offset(skip).limit(limit)
        result = await db.execute(query)
        logs = list(result.scalars().all())

        return logs, total

    @staticmethod
    async def get_logs_by_document(
        db: AsyncSession,
        document_id: str,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[AuditLog], int]:
        """Get audit logs for a specific document."""
        query = select(AuditLog).where(AuditLog.document_id == document_id)

        # Get total count
        count_result = await db.execute(
            select(AuditLog).where(AuditLog.document_id == document_id)
        )
        total = len(count_result.all())

        # Get paginated results
        query = query.order_by(AuditLog.created_at.desc()).offset(skip).limit(limit)
        result = await db.execute(query)
        logs = list(result.scalars().all())

        return logs, total

    @staticmethod
    async def get_logs_by_user(
        db: AsyncSession,
        user_id: str,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[AuditLog], int]:
        """Get audit logs for a specific user."""
        query = select(AuditLog).where(AuditLog.actor_id == user_id)

        # Get total count
        count_result = await db.execute(select(AuditLog).where(AuditLog.actor_id == user_id))
        total = len(count_result.all())

        # Get paginated results
        query = query.order_by(AuditLog.created_at.desc()).offset(skip).limit(limit)
        result = await db.execute(query)
        logs = list(result.scalars().all())

        return logs, total

    @staticmethod
    async def cleanup_old_logs(db: AsyncSession, retention_days: Optional[int] = None) -> int:
        """Clean up old audit logs beyond retention period."""
        from datetime import datetime, timedelta

        retention = retention_days or settings.audit_log_retention_days
        cutoff_date = datetime.utcnow() - timedelta(days=retention)

        from sqlalchemy import delete

        stmt = delete(AuditLog).where(AuditLog.created_at < cutoff_date)
        result = await db.execute(stmt)
        await db.commit()

        return result.rowcount
