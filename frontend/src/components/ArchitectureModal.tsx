type Props = { open: boolean; onClose: () => void };

export function ArchitectureModal({ open, onClose }: Props) {
  if (!open) return null;
  return (
    <div className="modal-backdrop" role="presentation" onClick={onClose}>
      <div className="modal" role="dialog" aria-modal="true" onClick={(e) => e.stopPropagation()}>
        <h3>Architecture (demo)</h3>
        <p className="muted" style={{ marginTop: 0 }}>
          End-to-end flow from sources to dashboard. Storage is JSON on disk instead of a warehouse database.
        </p>
        <ol style={{ paddingLeft: "1.1rem", lineHeight: 1.55 }}>
          <li>
            <strong>Sources</strong> — Historical CSV seed plus mock incremental API batches written under{" "}
            <code>data/raw/</code>.
          </li>
          <li>
            <strong>Ingestion</strong> — Orchestrated pulls with cursor-based <code>order_id</code> sequencing.
          </li>
          <li>
            <strong>Staging</strong> — Pandas cleansing: types, dedupe keys, derived <code>sales_amount</code>.
          </li>
          <li>
            <strong>Warehouse</strong> — Surrogate keys for dimensions; <code>fact_sales</code> grain = order line.
          </li>
          <li>
            <strong>Data marts</strong> — Curated JSON aggregates for KPIs and charts.
          </li>
          <li>
            <strong>Serving</strong> — FastAPI reads mart and warehouse files; React consumes REST JSON.
          </li>
        </ol>
        <button type="button" className="btn btn-primary" onClick={onClose}>
          Close
        </button>
      </div>
    </div>
  );
}
