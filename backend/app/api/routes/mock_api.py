import uuid

from fastapi import APIRouter, Query

from app.core.config import get_settings
from app.ingestion.incremental_source import (
    generate_order_batch,
    persist_incremental_pull,
    preview_order_batch,
)
from app.models.schemas import MockOrdersResponse

router = APIRouter()


@router.get("/mock-api/new-orders", response_model=MockOrdersResponse)
def mock_new_orders(
    count: int = Query(5, ge=1, le=50),
) -> MockOrdersResponse:
    settings = get_settings()
    n = count or settings.mock_api_default_batch
    orders = preview_order_batch(n)
    return MockOrdersResponse(batch_id=f"preview-{uuid.uuid4().hex[:8]}", orders=orders, count=len(orders))


@router.post("/mock-api/persist-batch", response_model=MockOrdersResponse)
def mock_persist_batch(
    count: int = Query(8, ge=1, le=100),
) -> MockOrdersResponse:
    settings = get_settings()
    orders, batch_id = generate_order_batch(settings.data_dir, count)
    persist_incremental_pull(settings.data_dir, orders, batch_id)
    clean = [{k: v for k, v in o.items() if not str(k).startswith("_")} for o in orders]
    return MockOrdersResponse(batch_id=batch_id, orders=clean, count=len(clean))
