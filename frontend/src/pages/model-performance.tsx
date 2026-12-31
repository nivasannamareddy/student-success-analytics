import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { PageHeader } from "@/components/shared/page-header"
import { KpiCard } from "@/components/shared/kpi-card"
import { CardGridSkeleton, ErrorState } from "@/components/shared/state-views"
import { useAsync } from "@/hooks/use-async"
import { useScenario } from "@/context/scenario-context"
import { api } from "@/lib/api"
import { Target, Crosshair, Activity, LineChart } from "lucide-react"

export default function ModelPerformance() {
  const { scenario } = useScenario()
  const metrics = useAsync(() => api.metrics(scenario), [scenario])

  const sortedCandidates = metrics.data
    ? Object.entries(metrics.data.candidates).sort((a, b) => b[1].cv_pr_auc - a[1].cv_pr_auc)
    : []

  return (
    <div>
      <PageHeader
        title="Model Performance"
        description="Cross-validated model comparison, held-out test evaluation, and diagnostic plots for the selected scenario."
      />

      {metrics.error && <ErrorState message={metrics.error} />}
      {metrics.loading && <CardGridSkeleton />}

      {metrics.data?.test_metrics && (
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <KpiCard label="Accuracy" value={metrics.data.test_metrics.accuracy.toFixed(3)} icon={Target} />
          <KpiCard label="Precision" value={metrics.data.test_metrics.precision.toFixed(3)} icon={Crosshair} />
          <KpiCard label="Recall" value={metrics.data.test_metrics.recall.toFixed(3)} icon={Activity} />
          <KpiCard label="PR-AUC" value={metrics.data.test_metrics.pr_auc.toFixed(3)} icon={LineChart} tone="success" />
        </div>
      )}

      <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Candidate Model Comparison</CardTitle>
            <CardDescription>Ranked by cross-validated PR-AUC (5-fold, excluding dummy baseline for selection).</CardDescription>
          </CardHeader>
          <CardContent className="pt-3">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Model</TableHead>
                  <TableHead>CV PR-AUC</TableHead>
                  <TableHead>Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {sortedCandidates.map(([name, info]) => (
                  <TableRow key={name}>
                    <TableCell className="capitalize">{name.replace(/_/g, " ")}</TableCell>
                    <TableCell>{info.cv_pr_auc.toFixed(4)}</TableCell>
                    <TableCell>
                      {metrics.data?.selected_model === name ? <Badge variant="success">Selected</Badge> : <Badge variant="secondary">Candidate</Badge>}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Evaluation Context</CardTitle>
          </CardHeader>
          <CardContent className="pt-3 text-sm text-[var(--color-text-secondary)]">
            {metrics.data?.test_metrics && (
              <>
                <p>
                  Evaluated once on a held-out test set of <strong className="text-[var(--color-text-primary)]">{metrics.data.test_metrics.n_test_samples}</strong>{" "}
                  students ({metrics.data.test_metrics.n_positive_class} at-risk, {(metrics.data.test_metrics.positive_class_rate * 100).toFixed(1)}%).
                </p>
                <p className="mt-2">
                  Brier score (calibration, lower is better): <strong className="text-[var(--color-text-primary)]">{metrics.data.test_metrics.brier_score.toFixed(4)}</strong>
                </p>
              </>
            )}
          </CardContent>
        </Card>
      </div>

      {metrics.data && (
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {(["confusion_matrix", "roc_curve", "pr_curve", "calibration_curve"] as const).map((key) => (
            <Card key={key}>
              <CardHeader>
                <CardTitle className="capitalize">{key.replace(/_/g, " ")}</CardTitle>
              </CardHeader>
              <CardContent className="pt-2">
                <img
                  src={api.figureUrl(metrics.data!.figures[key])}
                  alt={key}
                  className="w-full rounded-[var(--radius-sm)] border border-[var(--color-border)] bg-white p-1.5"
                />
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
