from pathlib import Path

from app.core import constants as c


def ensure_data_tree(data_root: Path) -> None:
    for sub in (
        c.RAW_HISTORICAL_DIR,
        c.RAW_INCREMENTAL_DIR,
        c.STAGING_DIR,
        c.WAREHOUSE_DIR,
        c.MARTS_DIR,
        c.LOGS_DIR,
        c.REFERENCE_DIR,
    ):
        (data_root / sub).mkdir(parents=True, exist_ok=True)


def path_raw_historical_csv(data_root: Path) -> Path:
    return data_root / c.RAW_HISTORICAL_DIR / c.HISTORICAL_CSV


def path_cursor(data_root: Path) -> Path:
    return data_root / c.RAW_INCREMENTAL_DIR / c.CURSOR_FILE
