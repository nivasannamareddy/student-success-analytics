# CohortIQ Frontend

React + TypeScript + Tailwind v4 + shadcn-style components + Recharts dashboard for the Student
Success Analytics system. Consumes the existing FastAPI backend in `../api/` — no new backend
service was introduced; `api/analytics.py` adds a handful of read-only endpoints (dataset summary,
paginated student table, scenario metrics, local SHAP explanation, documentation content) that
expose data already produced by the training/evaluation pipeline.

## Development

Run the FastAPI backend first (from the repo root):

```bash
make api
# or: .venv/bin/uvicorn api.main:app --reload --port 8000
```

Then, in this directory:

```bash
npm install
npm run dev
# http://localhost:5173
```

Vite proxies `/api` and `/static` to `http://localhost:8000` in dev (see `vite.config.ts`).

## Production build

```bash
npm run build
```

Set `VITE_API_BASE_URL` and `VITE_BACKEND_ORIGIN` if the API is not reverse-proxied under the same
origin as the built frontend.

## Structure

- `src/pages/` — one file per route (Executive Overview, Student Analytics, Individual/Batch
  Assessment, Model Performance, Explainable AI, Fairness Analysis, Intervention Insights, Reports).
- `src/components/shell/` — app shell: sidebar, topbar, mobile nav, command palette (⌘K).
- `src/components/ui/` — hand-written shadcn-style primitives (button, card, table, select, etc.).
- `src/lib/api.ts` — typed API client.
