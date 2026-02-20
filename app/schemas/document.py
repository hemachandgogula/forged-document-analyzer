"""Document schemas."""

from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class DocumentBase(BaseModel):
    """Base document schema."""

    filename: str = Field(..., min_length=1, max_length=255)
    file_size: int = Field(..., gt=0)
    file_type: str = Field(..., min_length=1, max_length=100)
    mime_type: str = Field(..., min_length=1, max_length=100)


class DocumentCreate(DocumentBase):
    """Schema for creating a document."""

    original_filename: str = Field(..., min_length=1, max_length=255)


class DocumentUpdate(BaseModel):
    """Schema for updating a document."""

    status: Optional[str] = None
    risk_score: Optional[int] = Field(None, ge=0, le=100)
    risk_level: Optional[str] = None
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    error_message: Optional[str] = None


class DocumentResponse(DocumentBase):
    """Schema for document response."""

    id: UUID
    original_filename: str
    file_path: str
    status: str
    risk_score: int
    risk_level: str
    confidence: float
    analysis_results: Optional[dict[str, Any]] = None
    detected_anomalies: Optional[list[dict[str, Any]]] = None
    metadata: Optional[dict[str, Any]] = None
    processing_time_ms: Optional[int] = None
    error_message: Optional[str] = None
    tenant_id: str
    uploaded_by: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentAnalysisResponse(BaseModel):
    """Schema for document analysis results."""

    document_id: UUID
    status: str
    risk_score: int
    risk_level: str
    confidence: float
    analysis_results: dict[str, Any]
    detected_anomalies: list[dict[str, Any]]
    processing_time_ms: int
    message: str


class DocumentListResponse(BaseModel):
    """Schema for document list response."""

    items: list[DocumentResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
