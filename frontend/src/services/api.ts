function apiUrl(path: string): string {
  const raw = import.meta.env.VITE_API_BASE;
  if (raw) {
    return `${String(raw).replace(/\/$/, "")}${path}`;
  }
  return `/api${path}`;
}

async function parseJson<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const t = await res.text();
    throw new Error(t || res.statusText);
  }
  return res.json() as Promise<T>;
}

export async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(apiUrl(path));
  return parseJson<T>(res);
}

export async function postJson<T>(path: string): Promise<T> {
  const res = await fetch(apiUrl(path), { method: "POST" });
  return parseJson<T>(res);
}

export const api = {
  health: () => getJson<{ status: string }>("/health"),
  pipelineStatus: () => getJson<PipelineStatus>("/pipeline/status"),
  pipelineRuns: () => getJson<PipelineRunIndex[]>("/pipeline/runs"),
  runPipeline: (batchSize?: number) =>
    postJson<PipelineRunSummary>(
      `/pipeline/run${batchSize ? `?batch_size=${batchSize}` : ""}`
    ),
  runIncremental: (batchSize?: number) =>
    postJson<PipelineRunSummary>(
      `/pipeline/run-incremental${batchSize ? `?batch_size=${batchSize}` : ""}`
    ),
  overview: () => getJson<MetricsOverview>("/metrics/overview"),
  dailySales: () => getJson<DailyRow[]>("/metrics/daily-sales"),
  monthlySales: () => getJson<MonthlyRow[]>("/metrics/monthly-sales"),
  categorySales: () => getJson<CategoryRow[]>("/metrics/category-sales"),
  countrySales: () => getJson<CountryRow[]>("/metrics/country-sales"),
  topProducts: () => getJson<TopProductRow[]>("/metrics/top-products"),
  paymentSplit: () => getJson<PaymentRow[]>("/metrics/payment-split"),
  orderStatusSplit: () => getJson<StatusRow[]>("/metrics/order-status-split"),
  segmentPerformance: () => getJson<SegmentRow[]>("/metrics/segment-performance"),
  customerFeatures: () => getJson<Record<string, unknown>[]>("/metrics/customer-features"),
  dqReport: () => getJson<DqReport>("/data-quality/report"),
  factSales: (page: number, pageSize: number) =>
    getJson<Paginated<Record<string, unknown>>>(
      `/warehouse/fact-sales?page=${page}&page_size=${pageSize}`
    ),
  dimCustomers: (page: number, pageSize: number) =>
    getJson<Paginated<Record<string, unknown>>>(
      `/warehouse/dim-customers?page=${page}&page_size=${pageSize}`
    ),
  dimProducts: (page: number, pageSize: number) =>
    getJson<Paginated<Record<string, unknown>>>(
      `/warehouse/dim-products?page=${page}&page_size=${pageSize}`
    ),
  dimDates: (page: number, pageSize: number) =>
    getJson<Paginated<Record<string, unknown>>>(
      `/warehouse/dim-dates?page=${page}&page_size=${pageSize}`
    ),
  mockNewOrders: (count = 5) =>
    getJson<MockOrdersResponse>(`/mock-api/new-orders?count=${count}`),
  persistMockBatch: (count = 8) =>
    postJson<MockOrdersResponse>(`/mock-api/persist-batch?count=${count}`),
};

export interface PipelineTask {
  task_id: string;
  status: string;
  started_at: string;
  finished_at?: string | null;
  rows_in?: number | null;
  rows_out?: number | null;
  error?: string | null;
}

export interface PipelineRunSummary {
  run_id: string;
  status: string;
  started_at: string;
  finished_at?: string | null;
  tasks: PipelineTask[];
}

export interface PipelineStatus {
  latest_run: PipelineRunSummary | null;
  scheduler_enabled: boolean;
  auto_ingest_seconds: number;
}

export interface PipelineRunIndex {
  run_id: string;
  status: string;
  started_at: string;
  finished_at?: string | null;
}

export interface MetricsOverview {
  total_revenue: number;
  total_orders: number;
  total_customers: number;
  total_products: number;
  average_order_value: number;
  total_profit: number;
  latest_order_date?: string | null;
  data_freshness_hours?: number | null;
}

export interface DailyRow {
  day: string;
  revenue: number;
  orders: number;
  profit: number;
}

export interface MonthlyRow {
  month: string;
  revenue: number;
  orders: number;
  profit: number;
}

export interface CategoryRow {
  category: string;
  revenue: number;
  orders: number;
  profit: number;
}

export interface CountryRow {
  customer_country: string;
  revenue: number;
  orders: number;
  profit: number;
}

export interface TopProductRow {
  product_id: string;
  product_name: string;
  category: string;
  revenue: number;
  units: number;
  orders: number;
}

export interface PaymentRow {
  payment_method: string;
  revenue: number;
  orders: number;
  share: number;
}

export interface StatusRow {
  order_status: string;
  orders: number;
  revenue: number;
  share: number;
}

export interface SegmentRow {
  segment: string;
  revenue: number;
  orders: number;
  profit: number;
}

export interface DqReport {
  generated_at: string;
  duplicate_order_ids: number;
  null_counts: Record<string, number>;
  failed_rules: string[];
  rows_validated: number;
  rows_passed: number;
  latest_order_timestamp?: string | null;
  freshness_hours?: number | null;
}

export interface Paginated<T> {
  total_rows: number;
  page: number;
  page_size: number;
  columns: string[];
  rows: T[];
}

export interface MockOrdersResponse {
  batch_id: string;
  orders: Record<string, unknown>[];
  count: number;
}
