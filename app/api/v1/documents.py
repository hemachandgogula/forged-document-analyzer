"""Document management and analysis endpoints."""

import asyncio
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    get_client_ip,
    get_current_user,
    get_db,
    get_tenant_from_user,
    get_user_agent,
    require_analyst_or_admin,
)
from app.models.document import Document, DocumentStatus
from app.models.user import User
from app.schemas.document import (
    DocumentAnalysisResponse,
    DocumentListResponse,
    DocumentResponse,
    DocumentUpdate,
)
from app.services.audit_service import AuditService as Audit
from app.services.document_service import DocumentService
from app.services.forgery_detection_service import ForgeryDetectionService
from app.services.risk_scoring_service import RiskScoringService

router = APIRouter()


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: Annotated[UploadFile, File(...)],
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(require_analyst_or_admin)],
    tenant_id: Annotated[str, Depends(get_tenant_from_user)],
    ip_address: Annotated[str | None, Depends(get_client_ip)] = None,
    user_agent: Annotated[str | None, Depends(get_user_agent)] = None,
):
    """Upload a new document for analysis."""
    # Check if tenant can upload more documents
    can_upload = await DocumentService.can_tenant_upload_document(db, tenant_id)
    if not can_upload:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Tenant document limit reached",
        )

    # Create document record
    document = await DocumentService.create_document(
        db=db,
        file=file,
        tenant_id=tenant_id,
        user_id=str(current_user.id),
        original_filename=file.filename or "unknown",
    )

    # Log document upload
    await Audit.create_log(
        db=db,
        action_type="document_upload",
        actor_id=str(current_user.id),
        actor_email=current_user.email,
        actor_role=current_user.role,
        tenant_id=tenant_id,
        resource_type="document",
        resource_id=str(document.id),
        document_id=str(document.id),
        ip_address=ip_address,
        user_agent=user_agent,
        status_code=status.HTTP_201_CREATED,
    )

    # Start async analysis in background
    asyncio.create_task(analyze_document_async(db, str(document.id), current_user))

    return document


@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    status_filter: str | None = Query(None, description="Filter by status"),
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(get_current_user)],
    tenant_id: Annotated[str, Depends(get_tenant_from_user)],
):
    """List documents for the current tenant."""
    documents, total = await DocumentService.get_documents_by_tenant(
        db=db,
        tenant_id=tenant_id,
        skip=skip,
        limit=limit,
        status=status_filter,
    )

    total_pages = (total + limit - 1) // limit

    return DocumentListResponse(
        items=documents,
        total=total,
        page=skip // limit + 1,
        page_size=limit,
        total_pages=total_pages,
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(get_current_user)],
    tenant_id: Annotated[str, Depends(get_tenant_from_user)],
):
    """Get document by ID."""
    document = await DocumentService.get_document_by_id(db, document_id)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    # Verify tenant access
    if document.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this document",
        )

    # Log document view
    await Audit.create_log(
        db=db,
        action_type="document_view",
        actor_id=str(current_user.id),
        actor_email=current_user.email,
        actor_role=current_user.role,
        tenant_id=tenant_id,
        resource_type="document",
        resource_id=document_id,
        document_id=document_id,
        status_code=status.HTTP_200_OK,
    )

    return document


@router.post("/{document_id}/analyze", response_model=DocumentAnalysisResponse)
async def analyze_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(require_analyst_or_admin)],
    tenant_id: Annotated[str, Depends(get_tenant_from_user)],
):
    """Trigger document analysis."""
    document = await DocumentService.get_document_by_id(db, document_id)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    # Verify tenant access
    if document.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this document",
        )

    # Perform analysis
    result = await ForgeryDetectionService.detect_forgery(document)

    # Calculate risk score
    risk_score, risk_level, confidence = RiskScoringService.calculate_risk_score(
        analysis_results=result["analysis_results"],
        detected_anomalies=result["detected_anomalies"],
    )

    # Update document with results
    await DocumentService.update_document(
        db=db,
        document_id=document_id,
        document_data=DocumentUpdate(
            status=DocumentStatus.ANALYZED,
            risk_score=risk_score,
            risk_level=risk_level,
            confidence=confidence,
            analysis_results=result["analysis_results"],
            detected_anomalies=result["detected_anomalies"],
            processing_time_ms=result["processing_time_ms"],
        ),
    )

    # Log analysis
    await Audit.create_log(
        db=db,
        action_type="document_analyze",
        actor_id=str(current_user.id),
        actor_email=current_user.email,
        actor_role=current_user.role,
        tenant_id=tenant_id,
        resource_type="document",
        resource_id=document_id,
        document_id=document_id,
        response_data={"risk_score": risk_score, "risk_level": risk_level},
        status_code=status.HTTP_200_OK,
    )

    return DocumentAnalysisResponse(
        document_id=document.id,
        status=DocumentStatus.ANALYZED,
        risk_score=risk_score,
        risk_level=risk_level,
        confidence=confidence,
        analysis_results=result["analysis_results"],
        detected_anomalies=result["detected_anomalies"],
        processing_time_ms=result["processing_time_ms"],
        message=f"Document analyzed. Risk level: {risk_level}",
    )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: Annotated[User, Depends(require_analyst_or_admin)],
    tenant_id: Annotated[str, Depends(get_tenant_from_user)],
):
    """Delete a document."""
    document = await DocumentService.get_document_by_id(db, document_id)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    # Verify tenant access
    if document.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this document",
        )

    success = await DocumentService.delete_document(db, document_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete document",
        )

    # Log deletion
    await Audit.create_log(
        db=db,
        action_type="document_delete",
        actor_id=str(current_user.id),
        actor_email=current_user.email,
        actor_role=current_user.role,
        tenant_id=tenant_id,
        resource_type="document",
        resource_id=document_id,
        document_id=document_id,
        status_code=status.HTTP_204_NO_CONTENT,
    )

    return None


async def analyze_document_async(
    db: AsyncSession, document_id: str, user: User
) -> None:
    """Async background task for document analysis."""
    try:
        # Create new session for background task
        from app.core.database import async_session_maker

        async with async_session_maker() as session:
            document = await DocumentService.get_document_by_id(session, document_id)
            if not document:
                return

            # Update status to processing
            await DocumentService.update_document(
                db=session,
                document_id=document_id,
                document_data=DocumentUpdate(status=DocumentStatus.PROCESSING),
            )

            # Perform analysis
            result = await ForgeryDetectionService.detect_forgery(document)

            # Calculate risk score
            risk_score, risk_level, confidence = RiskScoringService.calculate_risk_score(
                analysis_results=result["analysis_results"],
                detected_anomalies=result["detected_anomalies"],
            )

            # Update document with results
            await DocumentService.update_document(
                db=session,
                document_id=document_id,
                document_data=DocumentUpdate(
                    status=DocumentStatus.ANALYZED,
                    risk_score=risk_score,
                    risk_level=risk_level,
                    confidence=confidence,
                    analysis_results=result["analysis_results"],
                    detected_anomalies=result["detected_anomalies"],
                    processing_time_ms=result["processing_time_ms"],
                ),
            )

            # Log analysis
            await Audit.create_log(
                db=session,
                action_type="document_analyze",
                actor_id=str(user.id),
                actor_email=user.email,
                actor_role=user.role,
                tenant_id=str(document.tenant_id),
                resource_type="document",
                resource_id=document_id,
                document_id=document_id,
                response_data={"risk_score": risk_score, "risk_level": risk_level},
                status_code=status.HTTP_200_OK,
            )

    except Exception as e:
        # Log error
        from app.core.database import async_session_maker

        async with async_session_maker() as session:
            await DocumentService.update_document(
                db=session,
                document_id=document_id,
                document_data=DocumentUpdate(
                    status=DocumentStatus.FAILED,
                    error_message=str(e),
                ),
            )

            await Audit.create_log(
                db=session,
                action_type="system_error",
                actor_id=str(user.id),
                actor_email=user.email,
                actor_role=user.role,
                tenant_id=str(document.tenant_id),
                resource_type="document",
                resource_id=document_id,
                document_id=document_id,
                error_message=str(e),
                status_code=500,
            )
