from fastapi import APIRouter, Query

from app.core.config import get_settings
from app.models.schemas import PipelineRunSummary, PipelineStatusResponse
from app.orchestrator.pipeline import get_orchestrator

router = APIRouter()


@router.get("/status", response_model=PipelineStatusResponse)
def pipeline_status() -> PipelineStatusResponse:
    orch = get_orchestrator()
    raw = orch.latest_run()
    latest = PipelineRunSummary.model_validate(raw) if raw else None
    s = get_settings()
    return PipelineStatusResponse(
        latest_run=latest,
        scheduler_enabled=s.auto_ingest_seconds > 0,
        auto_ingest_seconds=s.auto_ingest_seconds,
    )


@router.get("/runs")
def pipeline_runs(limit: int = Query(50, ge=1, le=200)) -> list[dict]:
    return get_orchestrator().list_runs(limit=limit)


@router.post("/run")
def run_pipeline(batch_size: int | None = Query(None, ge=1, le=500)) -> dict:
    return get_orchestrator().run_full(batch_size=batch_size)


@router.post("/run-incremental")
def run_incremental(batch_size: int | None = Query(None, ge=1, le=500)) -> dict:
    return get_orchestrator().run_incremental(batch_size=batch_size)
