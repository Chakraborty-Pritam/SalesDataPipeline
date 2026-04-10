from typing import Any

import pandas as pd

from app.ingestion.historical import REQUIRED_COLUMNS
from app.ingestion.historical import load_historical_dataframe
from app.ingestion.incremental_source import load_all_incremental_orders


def _combine_raw(data_root) -> pd.DataFrame:
    hist = load_historical_dataframe(data_root)
    inc_rows = load_all_incremental_orders(data_root)
    if inc_rows:
        inc = pd.DataFrame(inc_rows)
        for col in REQUIRED_COLUMNS:
            if col not in inc.columns:
                inc[col] = None
        hist = pd.concat([hist, inc], ignore_index=True)
    return hist


def validate_raw_data(data_root) -> dict[str, Any]:
    df = _combine_raw(data_root)
    failed_rules: list[str] = []
    null_counts: dict[str, int] = {c: int(df[c].isna().sum()) for c in df.columns}

    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            failed_rules.append(f"missing_column:{col}")
            df[col] = None

    dup = int(df["order_id"].duplicated().sum()) if "order_id" in df.columns else 0
    if dup:
        failed_rules.append(f"duplicate_order_id_count:{dup}")

    if "quantity" in df.columns:
        bad_q = int((pd.to_numeric(df["quantity"], errors="coerce") <= 0).sum())
        if bad_q:
            failed_rules.append(f"quantity_non_positive:{bad_q}")

    if "price" in df.columns:
        bad_p = int((pd.to_numeric(df["price"], errors="coerce") < 0).sum())
        if bad_p:
            failed_rules.append(f"negative_price:{bad_p}")

    parsed_dates = pd.to_datetime(df["order_date"], errors="coerce")
    bad_dates = int(parsed_dates.isna().sum())
    if bad_dates:
        failed_rules.append(f"invalid_order_date:{bad_dates}")

    rows_validated = len(df)
    mask = pd.Series(True, index=df.index)
    if "order_id" in df.columns:
        mask &= ~df["order_id"].duplicated(keep=False)
    if "quantity" in df.columns:
        mask &= pd.to_numeric(df["quantity"], errors="coerce") > 0
    if "price" in df.columns:
        mask &= pd.to_numeric(df["price"], errors="coerce") >= 0
    mask &= parsed_dates.notna()
    rows_passed = int(mask.sum())

    latest_ts = None
    freshness_hours = None
    if parsed_dates.notna().any():
        max_dt = pd.Timestamp(parsed_dates.max())
        if pd.notna(max_dt):
            latest_ts = max_dt.isoformat()
            if max_dt.tzinfo is not None:
                max_dt = max_dt.tz_convert("UTC").tz_localize(None)
            delta = pd.Timestamp.utcnow() - max_dt
            freshness_hours = round(float(delta.total_seconds()) / 3600, 2)

    return {
        "dataframe": df,
        "parsed_dates": parsed_dates,
        "duplicate_order_ids": dup,
        "null_counts": null_counts,
        "failed_rules": failed_rules,
        "rows_validated": rows_validated,
        "rows_passed": rows_passed,
        "latest_order_timestamp": latest_ts,
        "freshness_hours": freshness_hours,
    }
