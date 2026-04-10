import { useCallback, useEffect, useState } from "react";
import { api, type DqReport } from "../services/api";

export function DataQuality() {
  const [r, setR] = useState<DqReport | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setErr(null);
      setR(await api.dqReport());
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Failed to load DQ report");
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const nullEntries = r ? Object.entries(r.null_counts).filter(([, v]) => v > 0).slice(0, 30) : [];

  return (
    <div>
      {err ? <div className="error-banner">{err}</div> : null}
      <div className="card chart-card">
        <h3>Validation summary</h3>
        <p className="muted">Produced during the <code>validate_raw_data</code> stage and persisted to JSON.</p>
        <div className="grid-kpi" style={{ marginTop: 12 }}>
          <div className="card">
            <h3>Rows validated</h3>
            <div className="value">{r?.rows_validated ?? "—"}</div>
          </div>
          <div className="card">
            <h3>Rows passed</h3>
            <div className="value">{r?.rows_passed ?? "—"}</div>
          </div>
          <div className="card">
            <h3>Duplicate order IDs</h3>
            <div className="value">{r?.duplicate_order_ids ?? "—"}</div>
          </div>
          <div className="card">
            <h3>Freshness (hours)</h3>
            <div className="value">{r?.freshness_hours ?? "—"}</div>
          </div>
        </div>
        <p className="muted" style={{ marginTop: 12 }}>
          Generated at: {r?.generated_at ?? "—"}
          {r?.latest_order_timestamp ? (
            <>
              {" "}
              · Latest order timestamp: <strong>{r.latest_order_timestamp}</strong>
            </>
          ) : null}
        </p>
      </div>

      <div className="card chart-card">
        <h3>Failed rules</h3>
        {r?.failed_rules?.length ? (
          <ul>
            {r.failed_rules.map((x) => (
              <li key={x}>{x}</li>
            ))}
          </ul>
        ) : (
          <p className="muted">No failed rules recorded.</p>
        )}
      </div>

      <div className="card chart-card">
        <h3>Null counts (non-zero)</h3>
        {nullEntries.length ? (
          <div className="table-wrap" style={{ maxHeight: 360 }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Column</th>
                  <th>Nulls</th>
                </tr>
              </thead>
              <tbody>
                {nullEntries.map(([k, v]) => (
                  <tr key={k}>
                    <td>{k}</td>
                    <td>{v}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="muted">No nulls flagged — or run the pipeline first.</p>
        )}
      </div>
    </div>
  );
}
