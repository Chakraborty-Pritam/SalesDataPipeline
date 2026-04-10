import { useCallback, useEffect, useState } from "react";
import { api, type Paginated } from "../services/api";
import { DataTable } from "../components/DataTable";

type Tab = "fact" | "dim_cust" | "dim_prod" | "dim_date";

export function WarehouseExplorer() {
  const [tab, setTab] = useState<Tab>("fact");
  const [page, setPage] = useState(1);
  const [data, setData] = useState<Paginated<Record<string, unknown>> | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const pageSize = 25;

  const load = useCallback(async () => {
    try {
      setErr(null);
      let res: Paginated<Record<string, unknown>>;
      if (tab === "fact") res = await api.factSales(page, pageSize);
      else if (tab === "dim_cust") res = await api.dimCustomers(page, pageSize);
      else if (tab === "dim_prod") res = await api.dimProducts(page, pageSize);
      else res = await api.dimDates(page, pageSize);
      setData(res);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Failed to load warehouse");
    }
  }, [tab, page]);

  useEffect(() => {
    void load();
  }, [load]);

  useEffect(() => {
    setPage(1);
  }, [tab]);

  const tabs: { id: Tab; label: string }[] = [
    { id: "fact", label: "fact_sales" },
    { id: "dim_cust", label: "dim_customers" },
    { id: "dim_prod", label: "dim_products" },
    { id: "dim_date", label: "dim_dates" },
  ];

  const totalPages = data ? Math.max(1, Math.ceil(data.total_rows / data.page_size)) : 1;

  return (
    <div>
      {err ? <div className="error-banner">{err}</div> : null}
      <div className="tabs">
        {tabs.map((t) => (
          <button
            key={t.id}
            type="button"
            className={`tab${tab === t.id ? " active" : ""}`}
            onClick={() => setTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </div>
      <div className="card chart-card">
        <h3>
          Preview · {data?.total_rows ?? 0} rows
        </h3>
        {data && data.columns.length ? (
          <DataTable columns={data.columns} rows={data.rows as Record<string, unknown>[]} fileBase={`warehouse_${tab}`} />
        ) : (
          <p className="muted">No rows — run the pipeline first.</p>
        )}
        <div className="pagination">
          <button type="button" className="btn btn-secondary" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
            Previous
          </button>
          <span className="muted">
            Page {page} / {totalPages}
          </span>
          <button
            type="button"
            className="btn btn-secondary"
            disabled={page >= totalPages}
            onClick={() => setPage((p) => p + 1)}
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
