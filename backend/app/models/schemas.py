from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"
    service: str = "mini-sales-pipeline"


class TaskRunRecord(BaseModel):
    task_id: str
    status: str
    started_at: str
    finished_at: str | None = None
    rows_in: int | None = None
    rows_out: int | None = None
    error: str | None = None


class PipelineRunSummary(BaseModel):
    run_id: str
    status: str
    started_at: str
    finished_at: str | None = None
    tasks: list[TaskRunRecord] = Field(default_factory=list)


class PipelineStatusResponse(BaseModel):
    latest_run: PipelineRunSummary | None = None
    scheduler_enabled: bool = False
    auto_ingest_seconds: int = 0


class MetricsOverview(BaseModel):
    total_revenue: float
    total_orders: int
    total_customers: int
    total_products: int
    average_order_value: float
    total_profit: float
    latest_order_date: str | None = None
    data_freshness_hours: float | None = None


class PaginatedPreview(BaseModel):
    total_rows: int
    page: int
    page_size: int
    columns: list[str]
    rows: list[dict[str, Any]]


class DataQualityReport(BaseModel):
    generated_at: str
    duplicate_order_ids: int
    null_counts: dict[str, int]
    failed_rules: list[str]
    rows_validated: int
    rows_passed: int
    latest_order_timestamp: str | None = None
    freshness_hours: float | None = None


class MockOrdersResponse(BaseModel):
    batch_id: str
    orders: list[dict[str, Any]]
    count: int
