import { useCallback, useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Cell,
} from "recharts";
import {
  api,
  type CategoryRow,
  type CountryRow,
  type DailyRow,
  type PaymentRow,
  type SegmentRow,
  type TopProductRow,
} from "../services/api";

const COLORS = ["#2563eb", "#0ea5e9", "#22c55e", "#eab308", "#f97316", "#a855f7", "#64748b"];

const moneyTick = (v: number) =>
  new Intl.NumberFormat(undefined, { notation: "compact", maximumFractionDigits: 1 }).format(v);

export function Analytics() {
  const [daily, setDaily] = useState<DailyRow[]>([]);
  const [category, setCategory] = useState<CategoryRow[]>([]);
  const [country, setCountry] = useState<CountryRow[]>([]);
  const [top, setTop] = useState<TopProductRow[]>([]);
  const [pay, setPay] = useState<PaymentRow[]>([]);
  const [seg, setSeg] = useState<SegmentRow[]>([]);
  const [err, setErr] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setErr(null);
      const [d, c, co, tp, p, s] = await Promise.all([
        api.dailySales(),
        api.categorySales(),
        api.countrySales(),
        api.topProducts(),
        api.paymentSplit(),
        api.segmentPerformance(),
      ]);
      const dSorted = [...d].sort((a, b) => a.day.localeCompare(b.day));
      setDaily(dSorted.slice(-90));
      setCategory(c.slice(0, 12));
      setCountry(co.slice(0, 12));
      setTop(tp.slice(0, 10));
      setPay(p);
      setSeg(s);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Failed to load analytics");
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <div>
      {err ? <div className="error-banner">{err}</div> : null}
      <div className="card chart-card">
        <h3>Daily sales trend</h3>
        <div style={{ width: "100%", height: 320 }}>
          <ResponsiveContainer>
            <LineChart data={daily} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="day" tick={{ fontSize: 11 }} minTickGap={24} />
              <YAxis tickFormatter={moneyTick} tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v: number) => moneyTick(v)} />
              <Legend />
              <Line type="monotone" dataKey="revenue" name="Revenue" stroke="#2563eb" strokeWidth={2} dot={false} isAnimationActive />
              <Line type="monotone" dataKey="profit" name="Profit" stroke="#22c55e" strokeWidth={2} dot={false} isAnimationActive />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: "1rem" }}>
        <div className="card chart-card">
          <h3>Category revenue</h3>
          <div style={{ width: "100%", height: 300 }}>
            <ResponsiveContainer>
              <BarChart data={category} layout="vertical" margin={{ left: 16, right: 16 }}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e2e8f0" />
                <XAxis type="number" tickFormatter={moneyTick} tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="category" width={100} tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v: number) => moneyTick(v)} />
                <Bar dataKey="revenue" fill="#2563eb" name="Revenue" isAnimationActive radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="card chart-card">
          <h3>Country / region performance</h3>
          <div style={{ width: "100%", height: 300 }}>
            <ResponsiveContainer>
              <BarChart data={country}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="customer_country" tick={{ fontSize: 10 }} interval={0} angle={-20} textAnchor="end" height={70} />
                <YAxis tickFormatter={moneyTick} tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v: number) => moneyTick(v)} />
                <Bar dataKey="revenue" fill="#0ea5e9" name="Revenue" isAnimationActive radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="card chart-card">
        <h3>Customer segment performance</h3>
        <div style={{ width: "100%", height: 260 }}>
          <ResponsiveContainer>
            <BarChart data={seg}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="segment" tick={{ fontSize: 11 }} />
              <YAxis tickFormatter={moneyTick} tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v: number) => moneyTick(v)} />
              <Bar dataKey="revenue" fill="#6366f1" name="Revenue" isAnimationActive radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", gap: "1rem" }}>
        <div className="card chart-card">
          <h3>Payment method split</h3>
          <div style={{ width: "100%", height: 280 }}>
            <ResponsiveContainer>
              <PieChart>
                <Pie data={pay} dataKey="revenue" nameKey="payment_method" cx="50%" cy="50%" outerRadius={90} label isAnimationActive>
                  {pay.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(v: number) => moneyTick(v)} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="card chart-card">
          <h3>Top products by revenue</h3>
          <div className="table-wrap" style={{ maxHeight: 280 }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Revenue</th>
                  <th>Units</th>
                </tr>
              </thead>
              <tbody>
                {top.map((r) => (
                  <tr key={r.product_id}>
                    <td>{r.product_name}</td>
                    <td>{moneyTick(r.revenue)}</td>
                    <td>{r.units}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
