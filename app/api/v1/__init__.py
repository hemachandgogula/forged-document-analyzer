"""API v1 routes."""

from fastapi import APIRouter

from app.api.v1 import auth, documents, tenants, users, audit

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(tenants.router, prefix="/tenants", tags=["Tenants"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(documents.router, prefix="/documents", tags=["Documents"])
api_router.include_router(audit.router, prefix="/audit", tags=["Audit Logs"])
