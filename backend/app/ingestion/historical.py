import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from app.utils.paths import path_raw_historical_csv


REQUIRED_COLUMNS = [
    "order_id",
    "order_date",
    "customer_id",
    "customer_name",
    "customer_city",
    "customer_country",
    "segment",
    "product_id",
    "product_name",
    "category",
    "subcategory",
    "price",
    "quantity",
    "discount",
    "sales_amount",
    "profit",
    "payment_method",
    "shipping_mode",
    "order_status",
]

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
COUNTRIES = ["United States", "Germany", "France", "United Kingdom", "Canada", "India", "Japan"]
CITIES = {
    "United States": ["New York", "Chicago", "Seattle", "Austin"],
    "Germany": ["Berlin", "Munich", "Hamburg"],
    "France": ["Paris", "Lyon"],
    "United Kingdom": ["London", "Manchester"],
    "Canada": ["Toronto", "Vancouver"],
    "India": ["Mumbai", "Bangalore"],
    "Japan": ["Tokyo", "Osaka"],
}
CATEGORIES = [
    ("Technology", "Phones"),
    ("Technology", "Accessories"),
    ("Furniture", "Chairs"),
    ("Furniture", "Tables"),
    ("Office Supplies", "Paper"),
    ("Office Supplies", "Binders"),
]
PAYMENTS = ["Card", "PayPal", "Invoice", "Apple Pay"]
SHIPPING = ["Standard", "Second Class", "First Class", "Same Day"]
STATUSES = ["Completed", "Shipped", "Processing", "Returned"]


def generate_synthetic_sales_csv(target: Path, n_rows: int, seed: int = 42) -> int:
    random.seed(seed)
    rows: list[dict] = []
    start = date.today() - timedelta(days=730)
    for i in range(1, n_rows + 1):
        country = random.choice(COUNTRIES)
        city = random.choice(CITIES[country])
        cat, sub = random.choice(CATEGORIES)
        unit_price = round(random.uniform(5, 450), 2)
        qty = random.randint(1, 8)
        discount = round(random.choice([0, 0, 0.05, 0.1, 0.15, 0.2]), 2)
        sales_amount = round(unit_price * qty * (1 - discount), 2)
        profit = round(sales_amount * random.uniform(0.08, 0.28), 2)
        odate = start + timedelta(days=random.randint(0, 729))
        rows.append(
            {
                "order_id": f"ORD-{i}",
                "order_date": odate.isoformat(),
                "customer_id": f"CUST-{random.randint(1, max(400, n_rows // 8))}",
                "customer_name": f"Customer {random.randint(1, 9999)}",
                "customer_city": city,
                "customer_country": country,
                "segment": random.choice(SEGMENTS),
                "product_id": f"SKU-{random.randint(100, 999)}",
                "product_name": f"{sub} Model {random.randint(10, 99)}",
                "category": cat,
                "subcategory": sub,
                "price": unit_price,
                "quantity": qty,
                "discount": discount,
                "sales_amount": sales_amount,
                "profit": profit,
                "payment_method": random.choice(PAYMENTS),
                "shipping_mode": random.choice(SHIPPING),
                "order_status": random.choices(STATUSES, weights=[0.72, 0.15, 0.08, 0.05])[0],
            }
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(target, index=False)
    return len(rows)


def ensure_historical_csv(data_root: Path, min_rows: int = 2000) -> tuple[int, str]:
    path = path_raw_historical_csv(data_root)
    if path.exists():
        df = pd.read_csv(path)
        if len(df) >= min_rows:
            return len(df), str(path)
    n = max(min_rows, 5000)
    written = generate_synthetic_sales_csv(path, n_rows=n)
    return written, str(path)


def load_historical_dataframe(data_root: Path) -> pd.DataFrame:
    path = path_raw_historical_csv(data_root)
    if not path.exists():
        ensure_historical_csv(data_root)
    return pd.read_csv(path)
