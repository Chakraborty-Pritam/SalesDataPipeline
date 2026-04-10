import { exportCsv, exportJson } from "../utils/export";

type Props = {
  columns: string[];
  rows: Record<string, unknown>[];
  fileBase: string;
};

export function DataTable({ columns, rows, fileBase }: Props) {
  return (
    <div>
      <div className="toolbar">
        <button type="button" className="btn btn-secondary" onClick={() => exportJson(rows, fileBase)}>
          Export JSON
        </button>
        <button type="button" className="btn btn-secondary" onClick={() => exportCsv(columns, rows, fileBase)}>
          Export CSV
        </button>
      </div>
      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              {columns.map((c) => (
                <th key={c}>{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={i}>
                {columns.map((c) => (
                  <td key={c}>{String(r[c] ?? "")}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
