import { useCallback, useEffect, useState } from "react";
import { api, type MetricsOverview, type PipelineStatus } from "../services/api";
import { KpiCard } from "../components/KpiCard";
import { StatusBadge } from "../components/StatusBadge";
import { useInterval } from "../hooks/useInterval";

const money = new Intl.NumberFormat(undefined, { style: "currency", currency: "USD", maximumFractionDigits: 0 });
const compact = new Intl.NumberFormat(undefined, { notation: "compact", maximumFractionDigits: 1 });

export function Dashboard() {
  const [overview, setOverview] = useState<MetricsOverview | null>(null);
  const [status, setStatus] = useState<PipelineStatus | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setErr(null);
      const [o, s] = await Promise.all([api.overview(), api.pipelineStatus()]);
      setOverview(o);
      setStatus(s);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Failed to load dashboard");
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);
  useInterval(load, 15000);

  return (
    <div>
      {err ? <div className="error-banner">{err}</div> : null}
      <div className="grid-kpi">
        <KpiCard title="Total revenue" value={money.format(overview?.total_revenue ?? 0)} />
        <KpiCard title="Total orders" value={compact.format(overview?.total_orders ?? 0)} />
        <KpiCard title="Customers (dim)" value={compact.format(overview?.total_customers ?? 0)} />
        <KpiCard title="Products (dim)" value={compact.format(overview?.total_products ?? 0)} />
        <KpiCard title="Average order value" value={money.format(overview?.average_order_value ?? 0)} />
        <KpiCard title="Profit" value={money.format(overview?.total_profit ?? 0)} />
      </div>
      <div className="card chart-card">
        <h3>Pipeline & freshness</h3>
        <p className="muted" style={{ marginBottom: 12 }}>
          Latest run reflects the lightweight orchestrator (DAG-style tasks, JSON run logs under{" "}
          <code>data/logs/</code>).
        </p>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "1rem", alignItems: "center" }}>
          <div>
            <div className="muted" style={{ fontSize: "0.8rem" }}>
              Latest pipeline status
            </div>
            {status?.latest_run ? (
              <div style={{ display: "flex", gap: 8, alignItems: "center", marginTop: 6 }}>
                <StatusBadge status={status.latest_run.status} />
                <span className="muted" style={{ fontSize: "0.85rem" }}>
                  {status.latest_run.finished_at ?? status.latest_run.started_at}
                </span>
              </div>
            ) : (
              <span className="muted">No run yet — use Pipeline Monitor.</span>
            )}
          </div>
          <div>
            <div className="muted" style={{ fontSize: "0.8rem" }}>
              Auto-ingestion (APScheduler)
            </div>
            <div style={{ marginTop: 6 }}>
              {status?.scheduler_enabled ? (
                <span className="pill pill-success">Every {status.auto_ingest_seconds}s</span>
              ) : (
                <span className="pill pill-neutral">Disabled (set PIPELINE_AUTO_INGEST_SECONDS)</span>
              )}
            </div>
          </div>
          <div>
            <div className="muted" style={{ fontSize: "0.8rem" }}>
              Data freshness (latest order)
            </div>
            <div style={{ marginTop: 6 }}>
              {overview?.latest_order_date ? (
                <>
                  <strong>{overview.latest_order_date}</strong>
                  <span className="muted" style={{ marginLeft: 8 }}>
                    (~{overview.data_freshness_hours ?? "—"} h ago)
                  </span>
                </>
              ) : (
                <span className="muted">Run pipeline to populate</span>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
