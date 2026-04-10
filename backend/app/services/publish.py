from pathlib import Path

import pandas as pd

from app.core import constants as c
from app.models.schemas import MetricsOverview
from app.utils.json_store import read_json, write_json


def publish_api_ready_outputs(data_root: Path) -> None:
    mdir = data_root / c.MARTS_DIR
    staging_orders = data_root / c.STAGING_DIR / c.STAGING_ORDERS
    dim_c = data_root / c.WAREHOUSE_DIR / c.DIM_CUSTOMERS
    dim_p = data_root / c.WAREHOUSE_DIR / c.DIM_PRODUCTS

    orders = read_json(staging_orders, default=[])
    customers = read_json(dim_c, default=[])
    products = read_json(dim_p, default=[])

    df = pd.DataFrame(orders) if orders else pd.DataFrame()
    total_revenue = float(df["sales_amount"].sum()) if len(df) and "sales_amount" in df.columns else 0.0
    total_orders = int(df["order_id"].nunique()) if len(df) and "order_id" in df.columns else 0
    total_customers = len(customers) if customers else 0
    total_products = len(products) if products else 0
    aov = round(total_revenue / total_orders, 2) if total_orders else 0.0
    total_profit = float(df["profit"].sum()) if len(df) and "profit" in df.columns else 0.0

    latest_order_date = None
    freshness = None
    if len(df) and "order_date" in df.columns:
        od = pd.to_datetime(df["order_date"], errors="coerce")
        if od.notna().any():
            max_dt = pd.Timestamp(od.max())
            latest_order_date = max_dt.date().isoformat()
            if max_dt.tzinfo is not None:
                max_dt = max_dt.tz_convert("UTC").tz_localize(None)
            delta = pd.Timestamp.utcnow() - max_dt
            freshness = round(float(delta.total_seconds()) / 3600, 2)

    overview = MetricsOverview(
        total_revenue=total_revenue,
        total_orders=total_orders,
        total_customers=total_customers,
        total_products=total_products,
        average_order_value=aov,
        total_profit=total_profit,
        latest_order_date=latest_order_date,
        data_freshness_hours=freshness,
    )
    write_json(mdir / c.API_READY_OVERVIEW, overview.model_dump())
