from fastapi import APIRouter

from app.api.routes import (
    data_quality,
    health,
    metrics,
    mock_api,
    pipeline,
    warehouse,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(pipeline.router, prefix="/pipeline", tags=["pipeline"])
api_router.include_router(metrics.router, prefix="/metrics", tags=["metrics"])
api_router.include_router(warehouse.router, prefix="/warehouse", tags=["warehouse"])
api_router.include_router(data_quality.router, tags=["data-quality"])
api_router.include_router(mock_api.router, tags=["mock-api"])
