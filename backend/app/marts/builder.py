import pandas as pd

from app.core import constants as c
from app.utils.json_store import write_json


def build_data_marts(orders_df: pd.DataFrame, data_root) -> None:
    mdir = data_root / c.MARTS_DIR
    df = orders_df.copy()
    df["order_date"] = pd.to_datetime(df["order_date"])

    df["_day"] = df["order_date"].dt.date.astype(str)
    daily = (
        df.groupby("_day", as_index=False)
        .agg(revenue=("sales_amount", "sum"), orders=("order_id", "nunique"), profit=("profit", "sum"))
        .rename(columns={"_day": "day"})
    )
    write_json(mdir / c.MART_DAILY, daily.to_dict(orient="records"))

    df["_month"] = df["order_date"].dt.to_period("M").astype(str)
    monthly = (
        df.groupby("_month", as_index=False)
        .agg(revenue=("sales_amount", "sum"), orders=("order_id", "nunique"), profit=("profit", "sum"))
        .rename(columns={"_month": "month"})
    )
    write_json(mdir / c.MART_MONTHLY, monthly.to_dict(orient="records"))

    cat = (
        df.groupby("category", as_index=False)
        .agg(revenue=("sales_amount", "sum"), orders=("order_id", "nunique"), profit=("profit", "sum"))
        .sort_values("revenue", ascending=False)
    )
    write_json(mdir / c.MART_CATEGORY, cat.to_dict(orient="records"))

    country = (
        df.groupby("customer_country", as_index=False)
        .agg(revenue=("sales_amount", "sum"), orders=("order_id", "nunique"), profit=("profit", "sum"))
        .sort_values("revenue", ascending=False)
    )
    write_json(mdir / c.MART_COUNTRY, country.to_dict(orient="records"))

    cust = (
        df.groupby(["customer_id", "segment"], as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            revenue=("sales_amount", "sum"),
            profit=("profit", "sum"),
        )
        .sort_values("revenue", ascending=False)
    )
    write_json(mdir / c.MART_CUSTOMER, cust.to_dict(orient="records"))

    top = (
        df.groupby(["product_id", "product_name", "category"], as_index=False)
        .agg(revenue=("sales_amount", "sum"), units=("quantity", "sum"), orders=("order_id", "nunique"))
        .sort_values("revenue", ascending=False)
        .head(25)
    )
    write_json(mdir / c.MART_TOP_PRODUCTS, top.to_dict(orient="records"))

    pay = (
        df.groupby("payment_method", as_index=False)
        .agg(revenue=("sales_amount", "sum"), orders=("order_id", "nunique"))
        .assign(share=lambda x: (x["revenue"] / x["revenue"].sum()).round(4))
    )
    write_json(mdir / c.MART_PAYMENT, pay.to_dict(orient="records"))

    status = (
        df.groupby("order_status", as_index=False)
        .agg(orders=("order_id", "nunique"), revenue=("sales_amount", "sum"))
        .assign(share=lambda x: (x["orders"] / x["orders"].sum()).round(4))
    )
    write_json(mdir / c.MART_ORDER_STATUS, status.to_dict(orient="records"))

    seg = (
        df.groupby("segment", as_index=False)
        .agg(revenue=("sales_amount", "sum"), orders=("order_id", "nunique"), profit=("profit", "sum"))
        .sort_values("revenue", ascending=False)
    )
    write_json(mdir / c.MART_SEGMENT, seg.to_dict(orient="records"))


def build_customer_features(orders_df: pd.DataFrame, data_root) -> int:
    df = orders_df.copy()
    df["order_date"] = pd.to_datetime(df["order_date"])
    asof = df["order_date"].max()
    recency = df.groupby("customer_id")["order_date"].max()
    g = df.groupby("customer_id", as_index=False).agg(
        total_orders=("order_id", "nunique"),
        total_spent=("sales_amount", "sum"),
        total_profit=("profit", "sum"),
    )
    g["avg_order_value"] = (g["total_spent"] / g["total_orders"]).round(2)
    g["recency_days"] = (asof - g["customer_id"].map(recency)).dt.days
    g["recency_days"] = g["recency_days"].fillna(0).astype(int)
    records = g.rename(columns={"customer_id": "customer_id"}).to_dict(orient="records")
    write_json(data_root / c.MARTS_DIR / c.CUSTOMER_FEATURES, records)
    return len(records)
