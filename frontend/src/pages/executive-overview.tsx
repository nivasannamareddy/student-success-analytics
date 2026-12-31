import { Users, AlertTriangle, GraduationCap, CalendarX } from "lucide-react"
import {
  Bar,
  BarChart,
  CartesianGrid,
  XAxis,
  YAxis,
  ResponsiveContainer,
  Tooltip as RechartsTooltip,
  ComposedChart,
  Line,
} from "recharts"
import { PageHeader } from "@/components/shared/page-header"
import { KpiCard } from "@/components/shared/kpi-card"
import { ChartCard } from "@/components/shared/chart-card"
import { ChartTooltip } from "@/components/shared/chart-tooltip"
import { CardGridSkeleton, ChartSkeleton, ErrorState } from "@/components/shared/state-views"
import { StudentTable } from "@/components/shared/student-table"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { useAsync } from "@/hooks/use-async"
import { useScenario } from "@/context/scenario-context"
import { api } from "@/lib/api"
import { axisTickStyle, chartColors } from "@/lib/chart-theme"

export default function ExecutiveOverview() {
  const { scenario } = useScenario()
  const summary = useAsync(() => api.datasetSummary(), [])
  const metrics = useAsync(() => api.metrics(scenario), [scenario])

  return (
    <div>
      <PageHeader
        title="Executive Overview"
        description="Dataset-wide metrics and model-driven risk signals across the UCI Student Performance cohort."
      />

      {summary.error && <ErrorState message={summary.error} />}
      {summary.loading && <CardGridSkeleton />}

      {summary.data && (
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <KpiCard
            label="Student Records"
            value={summary.data.total_records.toLocaleString()}
            context={`${summary.data.unique_students} unique students`}
            icon={Users}
          />
          <KpiCard
            label="At-Risk Rate"
            value={`${(summary.data.at_risk_rate * 100).toFixed(1)}%`}
            context={`${summary.data.at_risk_count} flagged records (G3 < 10)`}
            icon={AlertTriangle}
            tone="warning"
          />
          <KpiCard
            label="Average Final Grade"
            value={summary.data.avg_g3.toFixed(1)}
            context="Out of 20 points (G3)"
            icon={GraduationCap}
          />
          <KpiCard
            label="Average Absences"
            value={summary.data.avg_absences.toFixed(1)}
            context="School days missed per student"
            icon={CalendarX}
            tone="critical"
          />
        </div>
      )}

      {summary.data && (
        <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-3">
          {(() => {
            const highest = [...summary.data.attendance_vs_grade].sort((a, b) => b.at_risk_rate - a.at_risk_rate)[0]
            const lowest = [...summary.data.attendance_vs_grade].sort((a, b) => a.at_risk_rate - b.at_risk_rate)[0]
            const critical = summary.data.support_priority_distribution.find((t) => t.tier === "Critical")
            const subjects = Object.entries(summary.data.by_subject)
            const findings = [
              highest &&
                lowest && {
                  title: "Attendance correlates with risk",
                  body: `At-risk rate is ${(highest.at_risk_rate * 100).toFixed(0)}% for the "${highest.bucket}" absence bucket vs. ${(lowest.at_risk_rate * 100).toFixed(0)}% for "${lowest.bucket}".`,
                },
              critical && {
                title: "Critical-priority caseload",
                body: `${critical.count} students (${((critical.count / summary.data.total_records) * 100).toFixed(1)}%) fall into the Critical support-priority tier and warrant immediate advisor review.`,
              },
              subjects.length === 2 && {
                title: "Subject-level variation",
                body: `${subjects[0][0]} at-risk rate is ${(subjects[0][1].at_risk_rate * 100).toFixed(1)}% vs. ${(subjects[1][1].at_risk_rate * 100).toFixed(1)}% for ${subjects[1][0]}.`,
              },
            ].filter(Boolean) as { title: string; body: string }[]
            return findings.map((f) => (
              <Card key={f.title} className="p-4">
                <p className="text-xs font-semibold text-[var(--color-accent)]">{f.title}</p>
                <p className="mt-1.5 text-sm leading-relaxed text-[var(--color-text-secondary)]">{f.body}</p>
              </Card>
            ))
          })()}
        </div>
      )}

      <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-3">
        <ChartCard title="Final Grade Distribution (G3)" description="Count of students by grade band, 0–20 scale." className="lg:col-span-2">
          {summary.loading && <ChartSkeleton height={300} />}
          {summary.data && (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={summary.data.grade_distribution} margin={{ left: -16 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={chartColors.grid} vertical={false} />
                <XAxis dataKey="bucket" tick={axisTickStyle} axisLine={{ stroke: chartColors.grid }} tickLine={false} />
                <YAxis tick={axisTickStyle} axisLine={false} tickLine={false} />
                <RechartsTooltip content={<ChartTooltip />} cursor={{ fill: "var(--color-border)", opacity: 0.3 }} />
                <Bar dataKey="count" name="Students" fill={chartColors.accent} radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </ChartCard>

        <ChartCard title="Support-Priority Distribution" description="Rule-based triage tier across the full cohort.">
          {summary.loading && <ChartSkeleton height={300} />}
          {summary.data && (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={summary.data.support_priority_distribution} layout="vertical" margin={{ left: 8 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={chartColors.grid} horizontal={false} />
                <XAxis type="number" tick={axisTickStyle} axisLine={false} tickLine={false} />
                <YAxis dataKey="tier" type="category" tick={axisTickStyle} axisLine={false} tickLine={false} width={64} />
                <RechartsTooltip content={<ChartTooltip />} cursor={{ fill: "var(--color-border)", opacity: 0.3 }} />
                <Bar dataKey="count" name="Students" fill={chartColors.teal} radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </ChartCard>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-3">
        <ChartCard
          title="Attendance vs. Academic Performance"
          description="Average final grade and at-risk rate by absence bucket."
          className="lg:col-span-2"
        >
          {summary.loading && <ChartSkeleton height={280} />}
          {summary.data && (
            <ResponsiveContainer width="100%" height={280}>
              <ComposedChart data={summary.data.attendance_vs_grade} margin={{ left: -16 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={chartColors.grid} vertical={false} />
                <XAxis dataKey="bucket" tick={axisTickStyle} axisLine={{ stroke: chartColors.grid }} tickLine={false} />
                <YAxis yAxisId="left" tick={axisTickStyle} axisLine={false} tickLine={false} />
                <YAxis
                  yAxisId="right"
                  orientation="right"
                  tickFormatter={(v) => `${Math.round(v * 100)}%`}
                  tick={axisTickStyle}
                  axisLine={false}
                  tickLine={false}
                />
                <RechartsTooltip content={<ChartTooltip formatter={(v, n) => (n === "At-Risk Rate" ? `${(Number(v) * 100).toFixed(1)}%` : String(v))} />} />
                <Bar yAxisId="left" dataKey="avg_grade" name="Avg Grade" fill={chartColors.accent} radius={[6, 6, 0, 0]} barSize={28} />
                <Line yAxisId="right" dataKey="at_risk_rate" name="At-Risk Rate" stroke={chartColors.critical} strokeWidth={2} dot={{ r: 3 }} />
              </ComposedChart>
            </ResponsiveContainer>
          )}
        </ChartCard>

        <Card>
          <CardHeader>
            <CardTitle>Model Snapshot — {scenario === "early_stage" ? "Early-Stage" : "Later-Stage"}</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-3 pt-3">
            {metrics.loading && <ChartSkeleton height={180} />}
            {metrics.error && <ErrorState message={metrics.error} />}
            {metrics.data?.test_metrics && (
              <>
                <div className="flex items-center justify-between">
                  <span className="text-xs text-[var(--color-text-secondary)]">Selected model</span>
                  <Badge variant="outline" className="capitalize">
                    {metrics.data.selected_model.replace(/_/g, " ")}
                  </Badge>
                </div>
                {[
                  ["PR-AUC", metrics.data.test_metrics.pr_auc],
                  ["ROC-AUC", metrics.data.test_metrics.roc_auc],
                  ["Precision", metrics.data.test_metrics.precision],
                  ["Recall", metrics.data.test_metrics.recall],
                ].map(([label, value]) => (
                  <div key={label as string} className="flex items-center justify-between text-sm">
                    <span className="text-[var(--color-text-secondary)]">{label}</span>
                    <span className="font-medium text-[var(--color-text-primary)]">{(value as number).toFixed(3)}</span>
                  </div>
                ))}
                <p className="mt-1 text-[11px] leading-relaxed text-[var(--color-text-secondary)]">
                  Evaluated on {metrics.data.test_metrics.n_test_samples} held-out students (
                  {metrics.data.test_metrics.n_positive_class} at-risk).
                </p>
              </>
            )}
          </CardContent>
        </Card>
      </div>

      <div className="mt-4">
        <Card>
          <CardHeader>
            <CardTitle>Student Records</CardTitle>
          </CardHeader>
          <CardContent className="pt-3">
            <StudentTable pageSize={8} />
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
