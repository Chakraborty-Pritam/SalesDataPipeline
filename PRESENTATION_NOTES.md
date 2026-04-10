# Presentation talking points — Mini E-Commerce Data Pipeline

Use this as a 2–5 minute narrative. Adjust depth to your audience.

## Opening (30s)

“This is a **deliberately small but realistic** analytics pipeline: we ingest e-commerce orders from a **historical CSV** and a **simulated incremental API**, run **validation and transforms in Pandas**, materialize a **star schema into JSON files** instead of a database, build **business marts**, and expose everything through **FastAPI** with a **React dashboard** for monitoring and storytelling.”

## Why JSON and no Docker (20s)

“For a demo laptop and interviews, I optimized for **clarity and zero ops overhead**: you can open every layer under `data/` in the IDE, diff runs, and explain **medallion-style layering** without standing up Postgres or containers. In production you’d swap file sinks for **tables or Parquet** and keep the **same logical flow**.”

## Ingestion and freshness (45s)

“Historical data bootstraps from `sales_history.csv`. Incremental orders come from a **cursor-backed** generator so `order_id` values stay unique. Pulls land as JSON under `raw/incremental/`. I can **simulate streaming** by scheduling the incremental pipeline with **APScheduler** or by clicking **Run incremental** in the UI.”

## Orchestration vs Airflow (45s)

“Tasks are plain Python functions executed in **dependency order** with a `run_id`, per-task **start/end**, **rows in / rows out**, and **JSON run logs**. That mirrors how **Airflow** thinks: operators, task instances, and metadata — just without a scheduler database. In production this becomes a DAG in Airflow, Prefect, or Dagster hitting **object storage + a warehouse**.”

## Warehouse and marts (60s)

“After staging cleans types and keys, we build **dimensions** with surrogate keys and a **fact_sales** table at order grain. Marts pre-aggregate **daily and monthly revenue**, **category and country performance**, **segments**, **payment mix**, and **top products**. The API reads those JSON artifacts so the UI stays fast and dumb on purpose — same idea as a **semantic layer** or **precomputed aggregates**.”

## Data quality and observability (30s)

“Validation checks **schema**, **nulls**, **duplicate order IDs**, **business rules** like positive quantity, and **date parsing**. Results land in a **DQ report** JSON file. **Freshness** is derived from the latest `order_date` so stakeholders see how stale the mart is.”

## Close / future work (20s)

“I’ve also emitted **customer_features.json** for a future **ML** use case — RFM-style signals. Next steps would be Parquet partitions, stronger contracts, and a real warehouse — but the **pipeline shape** stays the same.”

## Likely Q&A

- **“Why not SQL?”** — Demonstrates dimensional thinking without DDL; production would map 1:1 to tables.  
- **“How do you scale?”** — Same stages; swap storage and compute (Spark, warehouse SQL, streaming).  
- **“Exactly-once?”** — Demo uses idempotent keys and dedupe on `order_id`; production needs stronger dedupe and SLAs.
