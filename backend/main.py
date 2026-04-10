import logging
import threading
from contextlib import asynccontextmanager
from pathlib import Path

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core import constants as c
from app.core.config import get_settings
from app.ingestion.historical import ensure_historical_csv, load_historical_dataframe
from app.ingestion.incremental_source import sync_cursor_from_orders_dataframe
from app.orchestrator.pipeline import get_orchestrator
from app.utils.paths import ensure_data_tree

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("sales_pipeline")

_scheduler: BackgroundScheduler | None = None


def _bootstrap_filesystem() -> None:
    settings = get_settings()
    ensure_data_tree(settings.data_dir)
    ensure_historical_csv(settings.data_dir, min_rows=2000)
    df = load_historical_dataframe(settings.data_dir)
    sync_cursor_from_orders_dataframe(df, settings.data_dir)


def _maybe_initial_pipeline() -> None:
    settings = get_settings()
    overview = settings.data_dir / c.MARTS_DIR / c.API_READY_OVERVIEW
    if overview.exists():
        return

    def _run() -> None:
        try:
            logger.info("Running initial end-to-end pipeline (first startup)")
            get_orchestrator().run_full()
        except Exception:  # noqa: BLE001
            logger.exception("Initial pipeline run failed")

    threading.Thread(target=_run, daemon=True).start()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _scheduler
    _bootstrap_filesystem()
    _maybe_initial_pipeline()

    settings = get_settings()
    if settings.auto_ingest_seconds and settings.auto_ingest_seconds > 0:
        _scheduler = BackgroundScheduler()

        def incremental_job() -> None:
            try:
                get_orchestrator().run_incremental()
            except Exception:  # noqa: BLE001
                logger.exception("Scheduled incremental pipeline failed")

        _scheduler.add_job(
            incremental_job,
            "interval",
            seconds=settings.auto_ingest_seconds,
            id="incremental_pipeline",
            replace_existing=True,
        )
        _scheduler.start()
        logger.info("APScheduler incremental pipeline every %ss", settings.auto_ingest_seconds)

    yield

    if _scheduler:
        _scheduler.shutdown(wait=False)
        _scheduler = None


app = FastAPI(title="Mini E-Commerce Data Pipeline API", lifespan=lifespan)
settings = get_settings()
origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router)


@app.get("/")
def root() -> dict:
    return {
        "service": "mini-sales-pipeline",
        "docs": "/docs",
        "health": "/health",
    }
