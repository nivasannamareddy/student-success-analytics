const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "/api"
const STATIC_BASE = import.meta.env.VITE_BACKEND_ORIGIN ?? ""

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail ? JSON.stringify(body.detail) : `Request failed: ${res.status}`)
  }
  return res.json()
}

export type Scenario = "early_stage" | "later_stage"

export interface DatasetSummary {
  total_records: number
  unique_students: number
  at_risk_count: number
  at_risk_rate: number
  avg_g3: number
  avg_absences: number
  grade_distribution: { bucket: string; count: number }[]
  support_priority_distribution: { tier: string; count: number }[]
  attendance_vs_grade: { bucket: string; avg_grade: number; at_risk_rate: number; n: number }[]
  by_subject: Record<string, { n_records: number; at_risk_rate: number; avg_g3: number }>
}

export interface StudentRecord {
  record_id: number
  school: string
  sex: string
  age: number
  address: string
  famsize: string
  Pstatus: string
  subject: string
  Medu: number
  Fedu: number
  Mjob: string
  Fjob: string
  studytime: number
  failures: number
  absences: number
  G1?: number
  G2?: number
  G3: number
  at_risk: number
  support_total: number
  parent_edu_avg: number
  social_index: number
}

export interface StudentPage {
  total: number
  page: number
  page_size: number
  records: StudentRecord[]
}

export interface ScenarioMetrics {
  scenario: Scenario
  selected_model: string
  candidates: Record<string, { cv_pr_auc: number; best_params: Record<string, unknown> }>
  test_metrics: {
    accuracy: number
    precision: number
    recall: number
    roc_auc: number
    pr_auc: number
    brier_score: number
    n_test_samples: number
    n_positive_class: number
    positive_class_rate: number
  } | null
  fairness: Record<string, { group: string; reliable_sample_size: boolean; [key: string]: unknown }[]> | null
  sensitive_attributes: string[]
  figures: Record<string, string>
}

export interface ModelInfo {
  scenario: Scenario
  model_name: string
  version_tag: string
  cv_pr_auc: number
  test_pr_auc: number | null
}

export interface PredictionResult {
  scenario: Scenario
  probability_at_risk: number
  predicted_at_risk: number
  support_priority: string
  suggested_support_options: string[]
}

export interface DocMeta {
  id: string
  title: string
  description: string
  available: boolean
}

export const api = {
  health: () => request<{ status: string; database_connected: boolean }>("/health"),
  modelInfo: () => request<ModelInfo[]>("/model-info"),
  datasetSummary: () => request<DatasetSummary>("/dataset/summary"),
  students: (params: { page: number; pageSize: number; subject?: string; atRisk?: number; search?: string }) => {
    const qs = new URLSearchParams({
      page: String(params.page),
      page_size: String(params.pageSize),
    })
    if (params.subject) qs.set("subject", params.subject)
    if (params.atRisk !== undefined) qs.set("at_risk", String(params.atRisk))
    if (params.search) qs.set("search", params.search)
    return request<StudentPage>(`/dataset/students?${qs.toString()}`)
  },
  metrics: (scenario: Scenario) => request<ScenarioMetrics>(`/metrics/${scenario}`),
  predict: (scenario: Scenario, student: Record<string, unknown>) =>
    request<PredictionResult>("/predict", {
      method: "POST",
      body: JSON.stringify({ scenario, student }),
    }),
  predictBatch: (scenario: Scenario, records: Record<string, unknown>[]) =>
    request<{
      summary: { scenario: Scenario; n_records: number; n_predicted_at_risk: number; mean_probability_at_risk: number }
      predictions: Record<string, unknown>[]
    }>(`/predict/batch?scenario=${scenario}`, {
      method: "POST",
      body: JSON.stringify(records),
    }),
  explain: (scenario: Scenario, student: Record<string, unknown>) =>
    request<{ scenario: Scenario; contributions: { feature: string; shap_value: number; direction: string }[] }>(
      "/predict/explain",
      { method: "POST", body: JSON.stringify({ scenario, student }) }
    ),
  docsList: () => request<DocMeta[]>("/docs/list"),
  docContent: (id: string) => request<{ id: string; content: string }>(`/docs/${id}`),
  figureUrl: (filename: string) => `${STATIC_BASE}/static/figures/${filename}`,
  reportUrl: (relPath: string) => `${STATIC_BASE}/static/reports/${relPath}`,
  sampleUrl: (filename: string) => `${STATIC_BASE}/static/samples/${filename}`,
}
