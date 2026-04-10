from __future__ import annotations

import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from app.core import constants as c
from app.core.config import Settings, get_settings
from app.ingestion.historical import ensure_historical_csv, load_historical_dataframe
from app.ingestion.incremental_source import (
    generate_order_batch,
    persist_incremental_pull,
    sync_cursor_from_orders_dataframe,
)
from app.marts.builder import build_customer_features, build_data_marts
from app.services.publish import publish_api_ready_outputs
from app.transform.staging import transform_staging
from app.transform.validate_raw import validate_raw_data
from app.utils.json_store import read_json, write_json
from app.utils.paths import ensure_data_tree
from app.warehouse.builder import build_dimensions, build_fact_table


@dataclass
class TaskResult:
    task_id: str
    status: str
    started_at: str
    finished_at: str | None = None
    rows_in: int | None = None
    rows_out: int | None = None
    error: str | None = None


@dataclass
class RunContext:
    settings: Settings
    run_id: str
    started_at: str
    data_root: Path
    extras: dict[str, Any] = field(default_factory=dict)


TaskFn = Callable[[RunContext], dict[str, Any]]


def _now_iso() -> str:
    return datetime.utcnow().isoformat() + "Z"


class PipelineOrchestrator:
    """Lightweight DAG-style runner with Airflow-like task records."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._lock = threading.Lock()
        self._latest_summary: dict[str, Any] | None = None

    def _tasks(self) -> list[tuple[str, TaskFn]]:
        return [
            ("bootstrap_historical_data", self._task_bootstrap),
            ("ingest_incremental_data", self._task_ingest),
            ("validate_raw_data", self._task_validate),
            ("transform_staging", self._task_staging),
            ("build_dimensions", self._task_dimensions),
            ("build_fact_table", self._task_fact),
            ("build_data_marts", self._task_marts),
            ("publish_api_ready_outputs", self._task_publish),
            ("write_run_logs_and_metrics", self._task_finalize_logs),
        ]

    def _task_bootstrap(self, ctx: RunContext) -> dict[str, Any]:
        ensure_data_tree(ctx.data_root)
        n, path = ensure_historical_csv(ctx.data_root, min_rows=2000)
        df = load_historical_dataframe(ctx.data_root)
        sync_cursor_from_orders_dataframe(df, ctx.data_root)
        return {"rows_in": 0, "rows_out": n, "detail": path}

    def _task_ingest(self, ctx: RunContext) -> dict[str, Any]:
        batch_size = ctx.extras.get("batch_size", self.settings.incremental_batch_size)
        orders, batch_id = generate_order_batch(ctx.data_root, int(batch_size))
        path = persist_incremental_pull(ctx.data_root, orders, batch_id)
        return {"rows_in": 0, "rows_out": len(orders), "detail": str(path), "batch_id": batch_id}

    def _task_validate(self, ctx: RunContext) -> dict[str, Any]:
        v = validate_raw_data(ctx.data_root)
        dq = {
            "generated_at": _now_iso(),
            "duplicate_order_ids": v["duplicate_order_ids"],
            "null_counts": v["null_counts"],
            "failed_rules": v["failed_rules"],
            "rows_validated": v["rows_validated"],
            "rows_passed": v["rows_passed"],
            "latest_order_timestamp": v["latest_order_timestamp"],
            "freshness_hours": v["freshness_hours"],
        }
        write_json(ctx.data_root / c.LOGS_DIR / c.DQ_REPORT, dq)
        ctx.extras["validated"] = v
        return {"rows_in": v["rows_validated"], "rows_out": v["rows_passed"]}

    def _task_staging(self, ctx: RunContext) -> dict[str, Any]:
        v = ctx.extras.get("validated")
        if v is None:
            v = validate_raw_data(ctx.data_root)
            ctx.extras["validated"] = v
        out = transform_staging(v, ctx.data_root)
        ctx.extras["orders_df"] = out["orders_df"]
        return {"rows_in": v["rows_passed"], "rows_out": out["rows_out"]}

    def _task_dimensions(self, ctx: RunContext) -> dict[str, Any]:
        df = ctx.extras["orders_df"]
        keys = build_dimensions(df, ctx.data_root)
        ctx.extras["key_maps"] = keys
        n_dates = len(keys.get("dim_dates", []))
        return {"rows_in": len(df), "rows_out": n_dates}

    def _task_fact(self, ctx: RunContext) -> dict[str, Any]:
        df = ctx.extras["orders_df"]
        keys = ctx.extras["key_maps"]
        n = build_fact_table(df, keys, ctx.data_root)
        return {"rows_in": len(df), "rows_out": n}

    def _task_marts(self, ctx: RunContext) -> dict[str, Any]:
        df = ctx.extras["orders_df"]
        build_data_marts(df, ctx.data_root)
        nf = build_customer_features(df, ctx.data_root)
        return {"rows_in": len(df), "rows_out": nf}

    def _task_publish(self, ctx: RunContext) -> dict[str, Any]:
        publish_api_ready_outputs(ctx.data_root)
        return {"rows_in": 0, "rows_out": 1}

    def _task_finalize_logs(self, ctx: RunContext) -> dict[str, Any]:
        return {"rows_in": 0, "rows_out": 0}

    def run_full(self, batch_size: int | None = None) -> dict[str, Any]:
        extras: dict[str, Any] = {}
        if batch_size is not None:
            extras["batch_size"] = batch_size
        return self._execute(include_ingest=True, extras=extras)

    def run_incremental(self, batch_size: int | None = None) -> dict[str, Any]:
        extras: dict[str, Any] = {}
        if batch_size is not None:
            extras["batch_size"] = batch_size
        return self._execute(include_ingest=True, skip_bootstrap=True, extras=extras)

    def _execute(
        self,
        *,
        include_ingest: bool,
        skip_bootstrap: bool = False,
        extras: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        with self._lock:
            ensure_data_tree(self.settings.data_dir)
            run_id = str(uuid.uuid4())
            started = _now_iso()
            ctx = RunContext(
                settings=self.settings,
                run_id=run_id,
                started_at=started,
                data_root=self.settings.data_dir,
                extras=extras or {},
            )
            tasks_out: list[TaskResult] = []
            overall = "success"

            task_list = self._tasks()
            if skip_bootstrap:
                task_list = [t for t in task_list if t[0] != "bootstrap_historical_data"]
            if not include_ingest:
                task_list = [t for t in task_list if t[0] != "ingest_incremental_data"]

            for task_id, fn in task_list:
                t0 = _now_iso()
                tr = TaskResult(task_id=task_id, status="running", started_at=t0)
                try:
                    metrics = fn(ctx)
                    tr.status = "success"
                    tr.finished_at = _now_iso()
                    tr.rows_in = metrics.get("rows_in")
                    tr.rows_out = metrics.get("rows_out")
                except Exception as e:  # noqa: BLE001
                    tr.status = "failed"
                    tr.finished_at = _now_iso()
                    tr.error = str(e)
                    overall = "failed"
                    tasks_out.append(tr)
                    break
                tasks_out.append(tr)

            finished = _now_iso()
            summary = {
                "run_id": run_id,
                "status": overall,
                "started_at": started,
                "finished_at": finished,
                "tasks": [t.__dict__ for t in tasks_out],
            }
            logs = ctx.data_root / c.LOGS_DIR
            runs = logs / "runs"
            runs.mkdir(parents=True, exist_ok=True)
            write_json(runs / f"{run_id}.json", summary)
            idx = read_json(logs / c.RUNS_INDEX, default=[])
            idx.insert(0, {"run_id": run_id, "status": overall, "started_at": started, "finished_at": finished})
            idx = idx[:200]
            write_json(logs / c.RUNS_INDEX, idx)
            write_json(logs / c.LATEST_RUN_SUMMARY, summary)
            self._latest_summary = summary
            return summary

    def latest_run(self) -> dict[str, Any] | None:
        if self._latest_summary:
            return self._latest_summary
        p = self.settings.data_dir / c.LOGS_DIR / c.LATEST_RUN_SUMMARY
        return read_json(p, default=None)

    def list_runs(self, limit: int = 50) -> list[dict[str, Any]]:
        idx = read_json(self.settings.data_dir / c.LOGS_DIR / c.RUNS_INDEX, default=[])
        return idx[:limit]


_orchestrator: PipelineOrchestrator | None = None


def get_orchestrator() -> PipelineOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = PipelineOrchestrator()
    return _orchestrator
