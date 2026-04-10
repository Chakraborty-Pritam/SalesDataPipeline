from typing import Any

from fastapi import APIRouter, Query

from app.core import constants as c
from app.core.config import get_settings
from app.models.schemas import PaginatedPreview
from app.utils.json_store import read_json

router = APIRouter()


def _paginate(items: list[dict[str, Any]], page: int, page_size: int) -> PaginatedPreview:
    total = len(items)
    start = (page - 1) * page_size
    slice_rows = items[start : start + page_size]
    columns = list(slice_rows[0].keys()) if slice_rows else []
    return PaginatedPreview(
        total_rows=total,
        page=page,
        page_size=page_size,
        columns=columns,
        rows=slice_rows,
    )


@router.get("/fact-sales", response_model=PaginatedPreview)
def fact_sales(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
) -> PaginatedPreview:
    data = read_json(get_settings().data_dir / c.WAREHOUSE_DIR / c.FACT_SALES, default=[])
    return _paginate(data, page, page_size)


@router.get("/dim-customers", response_model=PaginatedPreview)
def dim_customers(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
) -> PaginatedPreview:
    data = read_json(get_settings().data_dir / c.WAREHOUSE_DIR / c.DIM_CUSTOMERS, default=[])
    return _paginate(data, page, page_size)


@router.get("/dim-products", response_model=PaginatedPreview)
def dim_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
) -> PaginatedPreview:
    data = read_json(get_settings().data_dir / c.WAREHOUSE_DIR / c.DIM_PRODUCTS, default=[])
    return _paginate(data, page, page_size)


@router.get("/dim-dates", response_model=PaginatedPreview)
def dim_dates(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
) -> PaginatedPreview:
    data = read_json(get_settings().data_dir / c.WAREHOUSE_DIR / c.DIM_DATES, default=[])
    return _paginate(data, page, page_size)
