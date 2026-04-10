from datetime import datetime
from pathlib import Path

from app.core import constants as c
from app.transform.validate_raw import validate_raw_data
from app.utils.json_store import write_json


def build_and_persist_dq_report(data_root: Path) -> dict:
    v = validate_raw_data(data_root)
    report = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "duplicate_order_ids": v["duplicate_order_ids"],
        "null_counts": v["null_counts"],
        "failed_rules": v["failed_rules"],
        "rows_validated": v["rows_validated"],
        "rows_passed": v["rows_passed"],
        "latest_order_timestamp": v["latest_order_timestamp"],
        "freshness_hours": v["freshness_hours"],
    }
    write_json(data_root / c.LOGS_DIR / c.DQ_REPORT, report)
    return report
