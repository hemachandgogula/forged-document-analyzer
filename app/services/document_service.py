"""Document service."""

import os
import uuid
from datetime import datetime
from typing import Optional

from fastapi import HTTPException, status, UploadFile
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.document import Document, DocumentStatus, RiskLevel
from app.models.tenant import Tenant
from app.schemas.document import DocumentCreate, DocumentUpdate


class DocumentService:
    """Service for document operations."""

    @staticmethod
    async def ensure_upload_dirs() -> None:
        """Ensure upload directories exist."""
        os.makedirs(settings.upload_dir, exist_ok=True)

    @staticmethod
    async def validate_file(file: UploadFile) -> None:
        """Validate uploaded file."""
        if file.size and file.size > settings.max_file_size:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size exceeds maximum allowed size of {settings.max_file_size} bytes",
            )

        if file.content_type not in settings.allowed_file_types:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=f"File type {file.content_type} is not allowed",
            )

    @staticmethod
    async def save_file(file: UploadFile, tenant_id: str) -> tuple[str, int, str]:
        """Save uploaded file to disk."""
        await DocumentService.ensure_upload_dirs()

        # Generate unique filename
        file_extension = os.path.splitext(file.filename or "")[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        tenant_dir = os.path.join(settings.upload_dir, tenant_id)
        os.makedirs(tenant_dir, exist_ok=True)
        file_path = os.path.join(tenant_dir, unique_filename)

        # Save file
        file_size = 0
        with open(file_path, "wb") as f:
            content = await file.read()
            file_size = len(content)
            f.write(content)

        return file_path, file_size, unique_filename

    @staticmethod
    async def create_document(
        db: AsyncSession,
        file: UploadFile,
        tenant_id: str,
        user_id: str,
        original_filename: str,
    ) -> Document:
        """Create a new document record."""
        await DocumentService.validate_file(file)

        file_path, file_size, filename = await DocumentService.save_file(file, tenant_id)

        document = Document(
            filename=filename,
            original_filename=original_filename,
            file_path=file_path,
            file_size=file_size,
            file_type=os.path.splitext(original_filename)[1][1:].lower(),
            mime_type=file.content_type or "application/octet-stream",
            status=DocumentStatus.UPLOADED,
            risk_score=0,
            risk_level=RiskLevel.LOW,
            confidence=0.0,
            tenant_id=tenant_id,
            uploaded_by=user_id,
        )

        db.add(document)
        await db.commit()
        await db.refresh(document)
        return document

    @staticmethod
    async def get_document_by_id(db: AsyncSession, document_id: str) -> Optional[Document]:
        """Get document by ID."""
        result = await db.execute(select(Document).where(Document.id == document_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_documents_by_tenant(
        db: AsyncSession,
        tenant_id: str,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
    ) -> tuple[list[Document], int]:
        """Get documents for a tenant with pagination."""
        query = select(Document).where(Document.tenant_id == tenant_id)

        if status:
            query = query.where(Document.status == status)

        # Get total count
        count_result = await db.execute(select(Document).where(Document.tenant_id == tenant_id))
        if status:
            count_result = await db.execute(
                select(Document).where(
                    and_(Document.tenant_id == tenant_id, Document.status == status)
                )
            )
        total = len(count_result.all())

        # Get paginated results
        query = query.order_by(Document.created_at.desc()).offset(skip).limit(limit)
        result = await db.execute(query)
        documents = list(result.scalars().all())

        return documents, total

    @staticmethod
    async def update_document(
        db: AsyncSession, document_id: str, document_data: DocumentUpdate
    ) -> Optional[Document]:
        """Update document."""
        document = await DocumentService.get_document_by_id(db, document_id)
        if not document:
            return None

        for field, value in document_data.model_dump(exclude_unset=True).items():
            setattr(document, field, value)

        await db.commit()
        await db.refresh(document)
        return document

    @staticmethod
    async def delete_document(db: AsyncSession, document_id: str) -> bool:
        """Delete document and its file."""
        document = await DocumentService.get_document_by_id(db, document_id)
        if not document:
            return False

        # Delete file from disk
        try:
            if os.path.exists(document.file_path):
                os.remove(document.file_path)
        except Exception:
            pass

        await db.delete(document)
        await db.commit()
        return True

    @staticmethod
    async def get_document_file_path(db: AsyncSession, document_id: str) -> Optional[str]:
        """Get the file path for a document."""
        document = await DocumentService.get_document_by_id(db, document_id)
        if not document:
            return None
        return document.file_path
