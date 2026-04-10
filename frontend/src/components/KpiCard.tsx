type Props = { title: string; value: string; hint?: string };

export function KpiCard({ title, value, hint }: Props) {
  return (
    <div className="card">
      <h3>{title}</h3>
      <div className="value">{value}</div>
      {hint ? <div className="muted" style={{ marginTop: 6 }}>{hint}</div> : null}
    </div>
  );
}
