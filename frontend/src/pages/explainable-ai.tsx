import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { PageHeader } from "@/components/shared/page-header"
import { ChartSkeleton, ErrorState } from "@/components/shared/state-views"
import { useAsync } from "@/hooks/use-async"
import { useScenario } from "@/context/scenario-context"
import { api } from "@/lib/api"

export default function ExplainableAI() {
  const { scenario } = useScenario()
  const metrics = useAsync(() => api.metrics(scenario), [scenario])

  return (
    <div>
      <PageHeader
        title="Explainable AI"
        description="SHAP-based global feature importance for the selected model, showing which inputs most influence risk predictions on average."
      />

      {metrics.error && <ErrorState message={metrics.error} />}
      {metrics.loading && <ChartSkeleton height={420} />}

      {metrics.data && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle>Global Feature Importance — {metrics.data.selected_model.replace(/_/g, " ")}</CardTitle>
              <CardDescription>Mean absolute SHAP value per feature, held-out test evaluation.</CardDescription>
            </CardHeader>
            <CardContent className="pt-2">
              <img
                src={api.figureUrl(metrics.data.figures.shap_summary)}
                alt="SHAP summary"
                className="w-full rounded-[var(--radius-sm)] border border-[var(--color-border)] bg-white p-2"
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>How to Read This</CardTitle>
            </CardHeader>
            <CardContent className="pt-2 text-sm leading-relaxed text-[var(--color-text-secondary)]">
              <p>
                SHAP values quantify each feature's contribution to a specific prediction relative to the model's
                average output. They describe statistical associations the model has learned from historical data —
                not evidence of a causal relationship between a feature and academic outcomes.
              </p>
              <p className="mt-3">
                For a per-student breakdown, run an assessment on the{" "}
                <a href="/assess/individual" className="font-medium text-[var(--color-accent)] hover:underline">
                  Individual Student Assessment
                </a>{" "}
                page — the result panel includes the top contributing factors for that specific prediction.
              </p>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
