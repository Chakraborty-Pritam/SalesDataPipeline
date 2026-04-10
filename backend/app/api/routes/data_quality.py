from datetime import datetime

from fastapi import APIRouter

from app.core import constants as c
from app.core.config import get_settings
from app.models.schemas import DataQualityReport
from app.utils.json_store import read_json

router = APIRouter()


@router.get("/data-quality/report", response_model=DataQualityReport)
def data_quality_report() -> DataQualityReport:
    raw = read_json(get_settings().data_dir / c.LOGS_DIR / c.DQ_REPORT, default=None)
    if not raw:
        return DataQualityReport(
            generated_at=datetime.utcnow().isoformat() + "Z",
            duplicate_order_ids=0,
            null_counts={},
            failed_rules=["no_pipeline_run_yet"],
            rows_validated=0,
            rows_passed=0,
        )
    return DataQualityReport.model_validate(raw)
