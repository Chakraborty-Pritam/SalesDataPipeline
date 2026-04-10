import { useCallback, useEffect, useState } from "react";
import { api, type PipelineRunIndex, type PipelineRunSummary } from "../services/api";
import { StatusBadge } from "../components/StatusBadge";
import { TaskTimeline } from "../components/TaskTimeline";

export function PipelineMonitor() {
  const [runs, setRuns] = useState<PipelineRunIndex[]>([]);
  const [latest, setLatest] = useState<PipelineRunSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      setErr(null);
      const [r, s] = await Promise.all([api.pipelineRuns(), api.pipelineStatus()]);
      setRuns(r);
      setLatest(s.latest_run);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Failed to load pipeline");
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  async function onFull() {
    setLoading(true);
    setMsg(null);
    try {
      const sum = await api.runPipeline();
      setLatest(sum);
      setMsg(`Full pipeline ${sum.run_id} — ${sum.status}`);
      await refresh();
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Run failed");
    } finally {
      setLoading(false);
    }
  }

  async function onIncremental() {
    setLoading(true);
    setMsg(null);
    try {
      const sum = await api.runIncremental();
      setLatest(sum);
      setMsg(`Incremental ${sum.run_id} — ${sum.status}`);
      await refresh();
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Run failed");
    } finally {
      setLoading(false);
    }
  }

  async function onDemoBatch() {
    setLoading(true);
    setMsg(null);
    try {
      const batch = await api.persistMockBatch(10);
      setMsg(`Persisted mock batch ${batch.batch_id} (${batch.count} orders). Run pipeline to process.`);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Batch failed");
    } finally {
      setLoading(false);
    }
  }

  async function onPreviewMock() {
    setLoading(true);
    try {
      const batch = await api.mockNewOrders(6);
      setMsg(`Preview batch ${batch.batch_id} (${batch.count} ephemeral rows — not persisted).`);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Preview failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      {err ? <div className="error-banner">{err}</div> : null}
      {msg ? (
        <div className="card" style={{ marginBottom: "1rem", background: "#eff6ff", borderColor: "#bfdbfe" }}>
          {msg}
        </div>
      ) : null}
      <div className="toolbar">
        <button type="button" className="btn btn-primary" disabled={loading} onClick={() => void onFull()}>
          Run full pipeline
        </button>
        <button type="button" className="btn btn-secondary" disabled={loading} onClick={() => void onIncremental()}>
          Run incremental ingestion
        </button>
        <button type="button" className="btn btn-secondary" disabled={loading} onClick={() => void onDemoBatch()}>
          Generate demo batch (persist)
        </button>
        <button type="button" className="btn btn-secondary" disabled={loading} onClick={() => void onPreviewMock()}>
          Preview mock API
        </button>
        <button type="button" className="btn btn-secondary" disabled={loading} onClick={() => void refresh()}>
          Refresh
        </button>
      </div>

      <div className="card chart-card">
        <h3>Latest run — task timeline</h3>
        {latest ? (
          <>
            <div style={{ display: "flex", gap: 12, alignItems: "center", marginBottom: 12 }}>
              <StatusBadge status={latest.status} />
              <span className="muted">
                <code>{latest.run_id}</code> · {latest.finished_at ?? latest.started_at}
              </span>
            </div>
            <TaskTimeline tasks={latest.tasks} />
          </>
        ) : (
          <p className="muted">No runs recorded yet.</p>
        )}
      </div>

      <div className="card chart-card">
        <h3>Pipeline runs</h3>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Run ID</th>
                <th>Status</th>
                <th>Started</th>
                <th>Finished</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((r) => (
                <tr key={r.run_id}>
                  <td>
                    <code style={{ fontSize: "0.75rem" }}>{r.run_id}</code>
                  </td>
                  <td>
                    <StatusBadge status={r.status} />
                  </td>
                  <td>{r.started_at}</td>
                  <td>{r.finished_at ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
