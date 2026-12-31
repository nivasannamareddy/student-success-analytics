import { PageHeader } from "@/components/shared/page-header"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { ErrorState, ChartSkeleton } from "@/components/shared/state-views"
import { useAsync } from "@/hooks/use-async"
import { api } from "@/lib/api"

export default function InterventionInsights() {
  const summary = useAsync(() => api.datasetSummary(), [])

  const tierCopy: Record<string, { description: string; action: string; tone: "success" | "warning" | "critical" | "default" }> = {
    Low: {
      description: "No major risk factors identified from failures, attendance, or study time.",
      action: "Continue routine academic monitoring.",
      tone: "success",
    },
    Moderate: {
      description: "One risk factor present (e.g. limited study time or early course failure).",
      action: "Light-touch check-in; monitor for compounding factors next term.",
      tone: "default",
    },
    High: {
      description: "Two risk factors present, often attendance combined with low study time or failures.",
      action: "Schedule an advisor check-in and review attendance patterns with the student.",
      tone: "warning",
    },
    Critical: {
      description: "Three or more risk factors present, with no existing school support in place.",
      action: "Prioritize for immediate advisor review and evaluate eligibility for school-provided support.",
      tone: "critical",
    },
  }

  return (
    <div>
      <PageHeader
        title="Intervention Insights"
        description="Rule-based triage guidance derived from the dataset's risk-factor distribution — a starting point for human review, not an automated decision."
      />

      {summary.error && <ErrorState message={summary.error} />}
      {summary.loading && <ChartSkeleton height={320} />}

      {summary.data && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {summary.data.support_priority_distribution.map((tier) => {
            const copy = tierCopy[tier.tier]
            const pct = ((tier.count / summary.data!.total_records) * 100).toFixed(1)
            return (
              <Card key={tier.tier}>
                <CardHeader className="flex-row items-center justify-between space-y-0">
                  <CardTitle>{tier.tier} Priority</CardTitle>
                  <Badge variant={copy.tone}>
                    {tier.count} students · {pct}%
                  </Badge>
                </CardHeader>
                <CardContent className="pt-3 text-sm text-[var(--color-text-secondary)]">
                  <p>{copy.description}</p>
                  <p className="mt-2 font-medium text-[var(--color-text-primary)]">Suggested action</p>
                  <p>{copy.action}</p>
                </CardContent>
              </Card>
            )
          })}
        </div>
      )}

      <Card className="mt-4">
        <CardHeader>
          <CardTitle>Responsible Use</CardTitle>
        </CardHeader>
        <CardContent className="pt-2 text-sm leading-relaxed text-[var(--color-text-secondary)]">
          Priority tiers are computed from simple, transparent rules (failures, absences, study time, existing school
          support) over a historical dataset. They are decision-support signals only — every flagged case should be
          reviewed by a qualified staff member before any action is taken, and no student should be excluded from
          support based solely on an algorithmic tier.
        </CardContent>
      </Card>
    </div>
  )
}
