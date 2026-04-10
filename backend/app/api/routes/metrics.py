from fastapi import APIRouter

from app.core import constants as c
from app.core.config import get_settings
from app.models.schemas import MetricsOverview
from app.utils.json_store import read_json

router = APIRouter()


@router.get("/overview", response_model=MetricsOverview)
def metrics_overview() -> MetricsOverview:
    data = get_settings().data_dir
    raw = read_json(data / c.MARTS_DIR / c.API_READY_OVERVIEW, default=None)
    if raw:
        return MetricsOverview.model_validate(raw)
    return MetricsOverview(
        total_revenue=0,
        total_orders=0,
        total_customers=0,
        total_products=0,
        average_order_value=0,
        total_profit=0,
    )


@router.get("/daily-sales")
def daily_sales() -> list[dict]:
    return read_json(get_settings().data_dir / c.MARTS_DIR / c.MART_DAILY, default=[])


@router.get("/monthly-sales")
def monthly_sales() -> list[dict]:
    return read_json(get_settings().data_dir / c.MARTS_DIR / c.MART_MONTHLY, default=[])


@router.get("/category-sales")
def category_sales() -> list[dict]:
    return read_json(get_settings().data_dir / c.MARTS_DIR / c.MART_CATEGORY, default=[])


@router.get("/country-sales")
def country_sales() -> list[dict]:
    return read_json(get_settings().data_dir / c.MARTS_DIR / c.MART_COUNTRY, default=[])


@router.get("/top-products")
def top_products() -> list[dict]:
    return read_json(get_settings().data_dir / c.MARTS_DIR / c.MART_TOP_PRODUCTS, default=[])


@router.get("/payment-split")
def payment_split() -> list[dict]:
    return read_json(get_settings().data_dir / c.MARTS_DIR / c.MART_PAYMENT, default=[])


@router.get("/order-status-split")
def order_status_split() -> list[dict]:
    return read_json(get_settings().data_dir / c.MARTS_DIR / c.MART_ORDER_STATUS, default=[])


@router.get("/segment-performance")
def segment_performance() -> list[dict]:
    return read_json(get_settings().data_dir / c.MARTS_DIR / c.MART_SEGMENT, default=[])


@router.get("/customer-features")
def customer_features() -> list[dict]:
    """ML-friendly rolled-up customer attributes (post-pipeline)."""
    return read_json(get_settings().data_dir / c.MARTS_DIR / c.CUSTOMER_FEATURES, default=[])
