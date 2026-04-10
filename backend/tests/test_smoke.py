import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parent.parent
ROOT = BACKEND.parent
sys.path.insert(0, str(BACKEND))


@pytest.fixture()
def data_root(tmp_path: Path) -> Path:
    d = tmp_path / "data"
    d.mkdir()
    return d


def test_validate_and_staging_smoke(data_root: Path) -> None:
    from app.ingestion.historical import ensure_historical_csv
    from app.ingestion.incremental_source import sync_cursor_from_orders_dataframe
    from app.ingestion.historical import load_historical_dataframe
    from app.orchestrator.pipeline import PipelineOrchestrator
    from app.core.config import Settings

    settings = Settings(data_dir=data_root)
    ensure_historical_csv(data_root, min_rows=100)
    df = load_historical_dataframe(data_root)
    sync_cursor_from_orders_dataframe(df, data_root)

    orch = PipelineOrchestrator(settings=settings)
    summary = orch.run_full(batch_size=3)
    assert summary["status"] == "success"
    assert any(t["task_id"] == "build_fact_table" for t in summary["tasks"])
