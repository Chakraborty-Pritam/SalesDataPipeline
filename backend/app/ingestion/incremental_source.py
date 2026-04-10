import json
import random
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

from app.core import constants as c
from app.ingestion.historical import (
    CATEGORIES,
    COUNTRIES,
    CITIES,
    PAYMENTS,
    SEGMENTS,
    SHIPPING,
    STATUSES,
)
from app.utils.json_store import read_json, write_json
from app.utils.paths import path_cursor


def _cursor_defaults() -> dict:
    return {"next_order_seq": 1, "last_batch_id": None}


def load_cursor(data_root: Path) -> dict:
    p = path_cursor(data_root)
    cur = read_json(p, default=None)
    if not cur:
        return _cursor_defaults()
    return cur


def sync_cursor_from_orders_dataframe(df: pd.DataFrame, data_root: Path) -> None:
    max_seq = 0
    if df is not None and len(df) and "order_id" in df.columns:
        for oid in df["order_id"].astype(str):
            if oid.startswith("ORD-"):
                try:
                    max_seq = max(max_seq, int(oid.split("-", 1)[1]))
                except ValueError:
                    continue
    cur = load_cursor(data_root)
    next_needed = max_seq + 1
    cur["next_order_seq"] = max(int(cur.get("next_order_seq", 1)), next_needed)
    save_cursor(data_root, cur)


def save_cursor(data_root: Path, cursor: dict) -> None:
    write_json(path_cursor(data_root), cursor)


def preview_order_batch(batch_size: int, seed: int | None = None) -> list[dict]:
    """Ephemeral orders for mock API preview (does not advance ingestion cursor)."""
    if seed is not None:
        random.seed(seed)
    today = date.today()
    orders: list[dict] = []
    for _ in range(batch_size):
        country = random.choice(COUNTRIES)
        city = random.choice(CITIES[country])
        cat, sub = random.choice(CATEGORIES)
        unit_price = round(random.uniform(8, 320), 2)
        qty = random.randint(1, 6)
        discount = round(random.choice([0, 0, 0.05, 0.1, 0.15]), 2)
        sales_amount = round(unit_price * qty * (1 - discount), 2)
        profit = round(sales_amount * random.uniform(0.1, 0.3), 2)
        orders.append(
            {
                "order_id": f"ORD-PREVIEW-{uuid.uuid4().hex[:10]}",
                "order_date": (today - timedelta(days=random.randint(0, 14))).isoformat(),
                "customer_id": f"CUST-{random.randint(1, 900)}",
                "customer_name": f"Customer {random.randint(1, 12000)}",
                "customer_city": city,
                "customer_country": country,
                "segment": random.choice(SEGMENTS),
                "product_id": f"SKU-{random.randint(100, 999)}",
                "product_name": f"{sub} Live {random.randint(20, 99)}",
                "category": cat,
                "subcategory": sub,
                "price": unit_price,
                "quantity": qty,
                "discount": discount,
                "sales_amount": sales_amount,
                "profit": profit,
                "payment_method": random.choice(PAYMENTS),
                "shipping_mode": random.choice(SHIPPING),
                "order_status": random.choices(STATUSES, weights=[0.7, 0.18, 0.07, 0.05])[0],
            }
        )
    return orders


def generate_order_batch(data_root: Path, batch_size: int, seed: int | None = None) -> tuple[list[dict], str]:
    if seed is not None:
        random.seed(seed)
    cursor = load_cursor(data_root)
    seq_start = int(cursor.get("next_order_seq", 1))
    batch_id = datetime.utcnow().strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:8]
    orders: list[dict] = []
    today = date.today()
    for i in range(batch_size):
        seq = seq_start + i
        country = random.choice(COUNTRIES)
        city = random.choice(CITIES[country])
        cat, sub = random.choice(CATEGORIES)
        unit_price = round(random.uniform(8, 320), 2)
        qty = random.randint(1, 6)
        discount = round(random.choice([0, 0, 0.05, 0.1, 0.15]), 2)
        sales_amount = round(unit_price * qty * (1 - discount), 2)
        profit = round(sales_amount * random.uniform(0.1, 0.3), 2)
        orders.append(
            {
                "order_id": f"ORD-{seq}",
                "order_date": (today - timedelta(days=random.randint(0, 14))).isoformat(),
                "customer_id": f"CUST-{random.randint(1, 900)}",
                "customer_name": f"Customer {random.randint(1, 12000)}",
                "customer_city": city,
                "customer_country": country,
                "segment": random.choice(SEGMENTS),
                "product_id": f"SKU-{random.randint(100, 999)}",
                "product_name": f"{sub} Live {random.randint(20, 99)}",
                "category": cat,
                "subcategory": sub,
                "price": unit_price,
                "quantity": qty,
                "discount": discount,
                "sales_amount": sales_amount,
                "profit": profit,
                "payment_method": random.choice(PAYMENTS),
                "shipping_mode": random.choice(SHIPPING),
                "order_status": random.choices(STATUSES, weights=[0.7, 0.18, 0.07, 0.05])[0],
                "_source_batch": batch_id,
            }
        )
    cursor["next_order_seq"] = seq_start + batch_size
    cursor["last_batch_id"] = batch_id
    save_cursor(data_root, cursor)
    return orders, batch_id


def persist_incremental_pull(data_root: Path, orders: list[dict], batch_id: str) -> Path:
    inc_dir = data_root / c.RAW_INCREMENTAL_DIR
    inc_dir.mkdir(parents=True, exist_ok=True)
    fname = f"pull_{batch_id}.json"
    path = inc_dir / fname
    payload = {"batch_id": batch_id, "ingested_at": datetime.utcnow().isoformat() + "Z", "orders": orders}
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, default=str)
    return path


def load_all_incremental_orders(data_root: Path) -> list[dict]:
    inc_dir = data_root / c.RAW_INCREMENTAL_DIR
    if not inc_dir.exists():
        return []
    out: list[dict] = []
    for p in sorted(inc_dir.glob("pull_*.json")):
        try:
            with p.open(encoding="utf-8") as f:
                blob = json.load(f)
            for o in blob.get("orders", []):
                d = dict(o)
                d.pop("_source_batch", None)
                out.append(d)
        except (json.JSONDecodeError, OSError):
            continue
    return out
