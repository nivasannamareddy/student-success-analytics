import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { PageHeader } from "@/components/shared/page-header"
import { ChartSkeleton, ErrorState, EmptyState } from "@/components/shared/state-views"
import { useAsync } from "@/hooks/use-async"
import { useScenario } from "@/context/scenario-context"
import { api } from "@/lib/api"

export default function FairnessAnalysis() {
  const { scenario } = useScenario()
  const metrics = useAsync(() => api.metrics(scenario), [scenario])

  return (
    <div>
      <PageHeader
        title="Fairness Analysis"
        description="Subgroup performance audit across sensitive attributes. None of these attributes are used as model inputs."
      />

      {metrics.error && <ErrorState message={metrics.error} />}
      {metrics.loading && <ChartSkeleton height={400} />}

      {metrics.data && !metrics.data.fairness && (
        <EmptyState title="No fairness audit available" description="Run `make evaluate` to generate the fairness audit for this scenario." />
      )}

      {metrics.data?.fairness && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {Object.entries(metrics.data.fairness).map(([attribute, rows]) => (
            <Card key={attribute}>
              <CardHeader>
                <CardTitle className="capitalize">By {attribute}</CardTitle>
                <CardDescription>Recall and false-negative rate by subgroup.</CardDescription>
              </CardHeader>
              <CardContent className="pt-2">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Group</TableHead>
                      <TableHead>n</TableHead>
                      <TableHead>Recall</TableHead>
                      <TableHead>FNR</TableHead>
                      <TableHead>Reliable</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {rows.map((row) => (
                      <TableRow key={String(row.group)}>
                        <TableCell>{String(row.group)}</TableCell>
                        <TableCell>{String(row.n_samples)}</TableCell>
                        <TableCell>{Number(row.recall).toFixed(3)}</TableCell>
                        <TableCell>{Number(row.false_negative_rate).toFixed(3)}</TableCell>
                        <TableCell>
                          {row.reliable_sample_size ? (
                            <Badge variant="success">Yes</Badge>
                          ) : (
                            <Badge variant="warning">n &lt; 30</Badge>
                          )}
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
                {rows.some((r) => !r.reliable_sample_size) && (
                  <p className="mt-2 text-[11px] text-[var(--color-warning)]">
                    Groups with fewer than 30 samples have unreliable metric estimates and should not be used to draw
                    fairness conclusions.
                  </p>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      <Card className="mt-4">
        <CardHeader>
          <CardTitle>Scope of This Audit</CardTitle>
        </CardHeader>
        <CardContent className="pt-2 text-sm leading-relaxed text-[var(--color-text-secondary)]">
          This audit is computed on a historical dataset of Portuguese secondary students and is not validated on any
          other population. Sensitive attributes ({metrics.data?.sensitive_attributes.join(", ")}) are used only for
          this analysis — never as model input features.
        </CardContent>
      </Card>
    </div>
  )
}
