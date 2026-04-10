from pathlib import Path

import numpy as np
import pandas as pd

from app.core import constants as c
from app.ingestion.historical import REQUIRED_COLUMNS
from app.utils.json_store import write_json


def transform_staging(validated: dict, data_root: Path) -> dict:
    df: pd.DataFrame = validated["dataframe"].copy()
    parsed = validated["parsed_dates"]
    df["order_date"] = parsed

    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan

    if "sales_amount" in df.columns:
        sa = pd.to_numeric(df["sales_amount"], errors="coerce")
        need = sa.isna() | (sa <= 0)
        price = pd.to_numeric(df["price"], errors="coerce").fillna(0)
        qty = pd.to_numeric(df["quantity"], errors="coerce").fillna(0)
        disc = pd.to_numeric(df["discount"], errors="coerce").fillna(0)
        df.loc[need, "sales_amount"] = (price * qty * (1 - disc)).round(2)[need]

    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["discount"] = pd.to_numeric(df["discount"], errors="coerce").fillna(0)
    df["sales_amount"] = pd.to_numeric(df["sales_amount"], errors="coerce")
    df["profit"] = pd.to_numeric(df["profit"], errors="coerce")

    df = df.dropna(subset=["order_id", "order_date"])
    df = df.drop_duplicates(subset=["order_id"], keep="last")
    df = df[df["quantity"] > 0]
    df = df[df["price"] >= 0]

    staging = data_root / c.STAGING_DIR
    orders_records = df[REQUIRED_COLUMNS].to_dict(orient="records")
    write_json(staging / c.STAGING_ORDERS, orders_records)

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
    )
    write_json(staging / c.STAGING_CUSTOMERS, cust.to_dict(orient="records"))

    prod = (
        df[["product_id", "product_name", "category", "subcategory"]]
        .drop_duplicates(subset=["product_id"])
        .sort_values("product_id")
    )
    write_json(staging / c.STAGING_PRODUCTS, prod.to_dict(orient="records"))

    return {
        "orders_df": df,
        "rows_out": len(df),
    }
