function download(filename: string, content: string, mime: string) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export function exportJson(rows: unknown[], base: string) {
  download(`${base}.json`, JSON.stringify(rows, null, 2), "application/json");
}

export function exportCsv(columns: string[], rows: Record<string, unknown>[], base: string) {
  const esc = (v: unknown) => {
    const s = String(v ?? "");
    if (/[",\n]/.test(s)) return `"${s.replace(/"/g, '""')}"`;
    return s;
  };
  const header = columns.map(esc).join(",");
  const lines = rows.map((r) => columns.map((c) => esc(r[c])).join(","));
  download(`${base}.csv`, [header, ...lines].join("\n"), "text/csv");
}
