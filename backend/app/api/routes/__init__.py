"""
API routes initialization.
"""

from fastapi import APIRouter

from app.api.routes import health, dataset, training, detection, analysis, github, explainer, fixer, monitoring, hybrid


api_router = APIRouter(prefix="/api/v1")

api_router.include_router(health.router)
api_router.include_router(dataset.router)
api_router.include_router(training.router)
api_router.include_router(detection.router)
api_router.include_router(analysis.router)
api_router.include_router(github.router)
api_router.include_router(explainer.router)
api_router.include_router(fixer.router)
api_router.include_router(monitoring.router)
api_router.include_router(hybrid.router)
