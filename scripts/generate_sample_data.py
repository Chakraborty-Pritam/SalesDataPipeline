"""
Generate or refresh the historical sales CSV under data/raw/historical/.
Run from project root: python scripts/generate_sample_data.py
Or from backend context with PYTHONPATH set to backend.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.ingestion.historical import ensure_historical_csv  # noqa: E402


def main() -> None:
    data_root = ROOT / "data"
    data_root.mkdir(parents=True, exist_ok=True)
    n, path = ensure_historical_csv(data_root, min_rows=5000)
    print(f"Wrote {n} rows to {path}")


if __name__ == "__main__":
    main()
