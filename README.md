# Mini E-Commerce Data Pipeline Demo

Presentation-ready **local** sales / e-commerce analytics pipeline: CSV + mock incremental API → validation → staging → dimensional warehouse (JSON) → data marts (JSON) → **FastAPI** → **React (Vite)** dashboard.

- **No Docker**, **no SQL / Postgres** — layers are directories and JSON files under `data/`.
- **Python + npm** stack; optional **APScheduler** for timed incremental runs (`PIPELINE_AUTO_INGEST_SECONDS`).

## Architecture (ASCII)

```
[Historical CSV] ----\
                      --> [Ingestion Layer] --> [Staging] --> [Fact/Dimensions JSON] --> [Data Marts JSON] --> [FastAPI] --> [React Dashboard]
[Mock Incremental API]-/
```

| Layer | Location | Role |
|--------|-----------|------|
| Raw | `data/raw/historical/`, `data/raw/incremental/` | Source files; incremental pulls as `pull_*.json` + cursor |
| Staging | `data/staging/` | Cleaned entities (`orders_clean.json`, etc.) |
| Warehouse | `data/warehouse/` | `dim_*`, `fact_sales.json` |
| Marts | `data/marts/` | Aggregates, KPI snapshot `api_overview.json`, `customer_features.json` |
| Logs | `data/logs/` | Run JSON, DQ report, `runs_index.json` |

## Folder structure

```
project-root/
  backend/
    app/
      api/            # FastAPI routers
      core/           # settings, constants
      ingestion/      # historical CSV + incremental batches
      transform/      # validate + staging
      warehouse/      # dims + fact builder
      marts/          # mart + ML feature builders
      orchestrator/   # DAG-style task runner
      services/       # publish, DQ helpers
      utils/
      models/         # Pydantic schemas
      static/
    tests/
    main.py
    requirements.txt
  frontend/
    src/
      components/
      pages/
      services/
      hooks/
      types/          # (types live alongside services/api.ts)
    public/
    package.json
  data/               # raw, staging, warehouse, marts, logs, reference
  scripts/
  README.md
  PRESENTATION_NOTES.md
```

## Setup

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

API: [http://127.0.0.1:8000](http://127.0.0.1:8000) — OpenAPI at `/docs`.

**Environment (optional)**

| Variable | Meaning |
|----------|---------|
| `PIPELINE_AUTO_INGEST_SECONDS` | If set to a positive number, runs incremental pipeline on that interval (APScheduler) |
| `PIPELINE_DATA_DIR` | Override data root (default: `../data` from repo root) |
| `PIPELINE_CORS_ORIGINS` | Comma-separated origins for CORS |
| `PIPELINE_INCREMENTAL_BATCH_SIZE` | Default batch size for orchestrated incremental ingest |

On first startup, the app ensures `data/raw/historical/sales_history.csv` exists (generates **≥2k rows** if missing) and may trigger a **background** full pipeline once so the UI is not empty.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

UI: [http://localhost:5173](http://localhost:5173). Dev server proxies `/api/*` → backend (see `frontend/vite.config.ts`). To call the API directly instead, set `VITE_API_BASE=http://127.0.0.1:8000` in `frontend/.env`.

### Regenerate historical CSV only

From repo root:

```bash
python scripts/generate_sample_data.py
```

## Triggering the pipeline

| Action | How |
|--------|-----|
| Full run (bootstrap path + ingest batch + validate → marts) | `POST /pipeline/run` or UI **Run full pipeline** |
| Incremental-oriented run (skips historical bootstrap task) | `POST /pipeline/run-incremental` or UI button |
| Persist mock orders to `data/raw/incremental/` | `POST /mock-api/persist-batch?count=8` or UI **Generate demo batch** |
| Preview mock JSON only (no cursor / files) | `GET /mock-api/new-orders?count=5` |

## Simulated incremental ingestion

- **Cursor** file: `data/raw/incremental/ingestion_cursor.json` (`next_order_seq`) stays **ahead of** historical `ORD-*` ids after bootstrap sync.
- Each orchestrated ingest generates a new `ORD-{seq}` batch, writes `pull_<batch_id>.json`, and bumps the cursor so **duplicate business keys** are avoided across runs.

## JSON “warehouse” model

- **Fact** (`fact_sales.json`): grain = order line; surrogate `sales_key`; links to `customer_key`, `product_key`, `date_key`.
- **Dimensions**: `dim_customers`, `dim_products`, `dim_dates` (calendar attributes including week / weekday).
- **Marts**: daily/monthly trends, category, country, customer rollups, top products, payment and order-status splits, segment performance.
- **ML-oriented**: `customer_features.json` — `total_orders`, `total_spent`, `avg_order_value`, `recency_days`, etc.

## Airflow-inspired orchestration (mapping)

| This project | Typical Airflow / production |
|--------------|------------------------------|
| `PipelineOrchestrator` + ordered tasks | DAG definition (`PythonOperator`, etc.) |
| `run_id` + per-task status, rows in/out | Task instance metadata + XComs / metrics |
| `data/logs/runs/<run_id>.json`, `runs_index.json` | Metadata DB + UI tree |
| `validate_raw_data` task | Great Expectations / dbt tests / custom checks |
| Staging + warehouse JSON files | Bronze/Silver tables in a lakehouse or RDBMS |
| APScheduler interval | DAG `schedule_interval` or external trigger |
| FastAPI read path | Warehouse / semantic layer / BI tool |

Tasks (conceptual DAG): `bootstrap_historical_data` → `ingest_incremental_data` → `validate_raw_data` → `transform_staging` → `build_dimensions` → `build_fact_table` → `build_data_marts` → `publish_api_ready_outputs` → `write_run_logs_and_metrics`.

## API summary

- `GET /health`
- `GET /pipeline/status`, `GET /pipeline/runs`, `POST /pipeline/run`, `POST /pipeline/run-incremental`
- `GET /metrics/overview`, `daily-sales`, `monthly-sales`, `category-sales`, `country-sales`, `top-products`, `payment-split`, `order-status-split`, `segment-performance`, `customer-features`
- `GET /warehouse/fact-sales|dim-customers|dim-products|dim-dates` (paginated)
- `GET /data-quality/report`
- `GET /mock-api/new-orders`, `POST /mock-api/persist-batch`

## Demo script (2–5 minutes)

1. Start backend and frontend; open the dashboard banner and **Architecture** modal.
2. Show **Pipeline Monitor** → **Run full pipeline** → expand task timeline (rows in/out, success badges).
3. Open **Warehouse Explorer** — tab through fact vs dimensions; mention surrogate keys and star schema thinking.
4. **Analytics** — daily trend, category, country, segments, payment pie, top products.
5. **Data Quality** — duplicates, nulls, failed rules, freshness.
6. **Generate demo batch** → run incremental or full again → show row counts / charts updating.

## Example screenshots

_Add PNGs under `docs/screenshots/` (or your preferred folder) and link them here, for example:_

- `docs/screenshots/dashboard.png` — KPI cards + pipeline status  
- `docs/screenshots/pipeline.png` — runs table + task timeline  
- `docs/screenshots/analytics.png` — charts  

## Future improvements

- Partition raw/incremental files by date; compaction job.
- Stronger schema registry (e.g. JSON Schema) and contract tests.
- Replace file reads with object storage layout (S3-compatible) same patterns.
- dbt or SQL mesh **conceptually** over Parquet if you move off pure JSON.
- Feature store–style serving for `customer_features` + batch scoring.

## Optional ML feature table

`data/marts/customer_features.json` is ready for propensity / churn / LTV experiments: keys = `customer_id`, metrics = spend, frequency, recency, AOV.

## Tests (when you choose to run them)

```bash
cd backend
pytest tests -q
```

---

**Talking points:** see [PRESENTATION_NOTES.md](./PRESENTATION_NOTES.md).
