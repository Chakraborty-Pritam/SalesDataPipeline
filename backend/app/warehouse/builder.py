from datetime import datetime

import pandas as pd

from app.core import constants as c
from app.utils.json_store import write_json


def _month_name(m: int) -> str:
    return datetime(2000, m, 1).strftime("%B")


def build_dimensions(orders_df: pd.DataFrame, data_root) -> dict:
    wh = data_root / c.WAREHOUSE_DIR
    df = orders_df.copy()
    df["order_date"] = pd.to_datetime(df["order_date"])

    cust = (
        df[
            [
                "customer_id",
                "customer_name",
                "customer_city",
                "customer_country",
                "segment",
            ]
        ]
        .drop_duplicates(subset=["customer_id"])
        .sort_values("customer_id")
        .reset_index(drop=True)
    )
    cust.insert(0, "customer_key", range(1, len(cust) + 1))
    dim_cust = cust.to_dict(orient="records")
    write_json(wh / c.DIM_CUSTOMERS, dim_cust)

    prod = (
        df[["product_id", "product_name", "category", "subcategory"]]
        .drop_duplicates(subset=["product_id"])
        .sort_values("product_id")
        .reset_index(drop=True)
    )
    prod.insert(0, "product_key", range(1, len(prod) + 1))
    dim_prod = prod.to_dict(orient="records")
    write_json(wh / c.DIM_PRODUCTS, dim_prod)

    unique_dates = sorted(df["order_date"].dt.normalize().unique())
    dim_dates: list[dict] = []
    for i, d in enumerate(unique_dates, start=1):
        ts = pd.Timestamp(d)
        dim_dates.append(
            {
                "date_key": i,
                "full_date": ts.date().isoformat(),
                "day": int(ts.day),
                "month": int(ts.month),
                "month_name": _month_name(int(ts.month)),
                "quarter": int((ts.month - 1) // 3 + 1),
                "year": int(ts.year),
                "week": int(ts.isocalendar().week),
                "weekday": int(ts.weekday()),
            }
        )
    write_json(wh / c.DIM_DATES, dim_dates)

    ck = cust.set_index("customer_id")["customer_key"].to_dict()
    pk = prod.set_index("product_id")["product_key"].to_dict()
    dk = {pd.Timestamp(x["full_date"]).normalize(): x["date_key"] for x in dim_dates}

    return {"customer_key_map": ck, "product_key_map": pk, "date_key_map": dk, "dim_dates": dim_dates}


def build_fact_table(orders_df: pd.DataFrame, key_maps: dict, data_root) -> int:
    wh = data_root / c.WAREHOUSE_DIR
    df = orders_df.copy()
    df["order_date"] = pd.to_datetime(df["order_date"]).dt.normalize()

    facts: list[dict] = []
    sales_key = 1
    ck = key_maps["customer_key_map"]
    pk = key_maps["product_key_map"]
    dk = key_maps["date_key_map"]

    for _, row in df.iterrows():
        od = pd.Timestamp(row["order_date"]).normalize()
        date_key = dk.get(od)
        if date_key is None:
            continue
        facts.append(
            {
                "sales_key": sales_key,
                "order_id": row["order_id"],
                "customer_key": int(ck.get(row["customer_id"], 0)),
                "product_key": int(pk.get(row["product_id"], 0)),
                "date_key": int(date_key),
                "quantity": float(row["quantity"]),
                "unit_price": float(row["price"]),
                "discount": float(row.get("discount") or 0),
                "sales_amount": float(row["sales_amount"]),
                "profit": float(row.get("profit") or 0),
                "payment_method": row["payment_method"],
                "shipping_mode": row["shipping_mode"],
                "order_status": row["order_status"],
            }
        )
        sales_key += 1

    write_json(wh / c.FACT_SALES, facts)
    return len(facts)
