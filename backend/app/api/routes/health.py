"""
Health check and status API endpoints.
"""

from datetime import datetime
from typing import Dict, Any

from fastapi import APIRouter, status
from pydantic import BaseModel

from app.core.config import settings
from app.core.logging import logger


router = APIRouter(prefix="/health", tags=["Health"])


class HealthResponse(BaseModel):
    """Health check response model."""
    
    status: str
    app_name: str
    version: str
    environment: str
    timestamp: datetime


class StatusResponse(BaseModel):
    """Detailed status response model."""
    
    status: str
    app_name: str
    version: str
    environment: str
    timestamp: datetime
    services: Dict[str, str]


@router.get(
    "",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Basic health check"
)
async def health_check() -> HealthResponse:
    """
    Basic health check endpoint.
    
    Returns:
        HealthResponse: Application health status
    """
    logger.info("Health check requested")
    
    return HealthResponse(
        status="healthy",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        timestamp=datetime.utcnow()
    )


@router.get(
    "/status",
    response_model=StatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Detailed status check"
)
async def status_check() -> StatusResponse:
    """
    Detailed status check with service information.
    
    Returns:
        StatusResponse: Detailed application status
    """
    logger.info("Status check requested")
    
    services = {
        "api": "operational",
        "database": "not_configured",
        "ml_model": "not_loaded",
        "github_integration": "not_configured"
    }
    
    return StatusResponse(
        status="operational",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        timestamp=datetime.utcnow(),
        services=services
    )
