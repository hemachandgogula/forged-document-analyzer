"""Document tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_upload_document(authenticated_client: AsyncClient, temp_image_file):
    """Test document upload."""
    files = {"file": ("test.jpg", temp_image_file, "image/jpeg")}
    response = await authenticated_client.post("/api/v1/documents/upload", files=files)
    assert response.status_code == 201
    data = response.json()
    assert data["filename"]
    assert data["status"] == "uploaded"


@pytest.mark.asyncio
async def test_list_documents(authenticated_client: AsyncClient):
    """Test listing documents."""
    response = await authenticated_client.get("/api/v1/documents/")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_document(authenticated_client: AsyncClient, test_document):
    """Test getting a specific document."""
    response = await authenticated_client.get(f"/api/v1/documents/{test_document.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(test_document.id)


@pytest.mark.asyncio
async def test_analyze_document(authenticated_client: AsyncClient, test_document):
    """Test document analysis."""
    response = await authenticated_client.post(f"/api/v1/documents/{test_document.id}/analyze")
    assert response.status_code == 200
    data = response.json()
    assert "risk_score" in data
    assert "risk_level" in data
    assert "confidence" in data


@pytest.mark.asyncio
async def test_delete_document(authenticated_client: AsyncClient, test_document):
    """Test document deletion."""
    response = await authenticated_client.delete(f"/api/v1/documents/{test_document.id}")
    assert response.status_code == 204
