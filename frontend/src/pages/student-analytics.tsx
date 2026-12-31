import * as React from "react"
import {
  CartesianGrid,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip as RechartsTooltip,
  XAxis,
  YAxis,
  ZAxis,
  Bar,
  BarChart,
  Legend,
} from "recharts"
import { PageHeader } from "@/components/shared/page-header"
import { ChartCard } from "@/components/shared/chart-card"
import { ChartTooltip } from "@/components/shared/chart-tooltip"
import { ChartSkeleton, ErrorState } from "@/components/shared/state-views"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { StudentTable } from "@/components/shared/student-table"
import { useAsync } from "@/hooks/use-async"
import { api, type StudentRecord } from "@/lib/api"
import { axisTickStyle, chartColors } from "@/lib/chart-theme"

function average(nums: number[]): number {
  return nums.length ? nums.reduce((a, b) => a + b, 0) / nums.length : 0
}

export default function StudentAnalytics() {
  const students = useAsync(() => api.students({ page: 1, pageSize: 1044 }), [])

  const grouped = React.useMemo(() => {
    if (!students.data) return null
    const records = students.data.records as StudentRecord[]

    const byStudytime = [1, 2, 3, 4].map((level) => ({
      level: `Studytime ${level}`,
      avg_grade: Number(average(records.filter((r) => r.studytime === level).map((r) => r.G3)).toFixed(2)),
    }))

    const byParentEdu = [0, 1, 2, 3, 4].map((edu) => {
      const subset = records.filter((r) => Math.round(r.parent_edu_avg) === edu)
      return { level: `Edu ${edu}`, avg_grade: Number(average(subset.map((r) => r.G3)).toFixed(2)), n: subset.length }
    }).filter((d) => d.n > 0)

    const scatterAtRisk = records.filter((r) => r.at_risk).map((r) => ({ absences: r.absences, G3: r.G3 }))
    const scatterOk = records.filter((r) => !r.at_risk).map((r) => ({ absences: r.absences, G3: r.G3 }))

    return { byStudytime, byParentEdu, scatterAtRisk, scatterOk }
  }, [students.data])

  return (
    <div>
      <PageHeader
        title="Student Performance Analytics"
        description="Interactive exploration of how engagement, study habits, and family context relate to academic outcomes."
      />

      {students.error && <ErrorState message={students.error} />}

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <ChartCard title="Absences vs. Final Grade" description="Each point is one student record, colored by risk status.">
          {students.loading && <ChartSkeleton height={300} />}
          {grouped && (
            <ResponsiveContainer width="100%" height={300}>
              <ScatterChart margin={{ left: -16, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={chartColors.grid} />
                <XAxis type="number" dataKey="absences" name="Absences" tick={axisTickStyle} axisLine={{ stroke: chartColors.grid }} tickLine={false} />
                <YAxis type="number" dataKey="G3" name="Final Grade" tick={axisTickStyle} axisLine={false} tickLine={false} domain={[0, 20]} />
                <ZAxis range={[36, 36]} />
                <RechartsTooltip content={<ChartTooltip />} cursor={{ strokeDasharray: "3 3" }} />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Scatter name="On-track" data={grouped.scatterOk} fill={chartColors.teal} opacity={0.65} />
                <Scatter name="At-risk" data={grouped.scatterAtRisk} fill={chartColors.critical} opacity={0.75} />
              </ScatterChart>
            </ResponsiveContainer>
          )}
        </ChartCard>

        <ChartCard title="Average Grade by Weekly Study Time" description="Study time coded 1 (<2h) to 4 (>10h) per week.">
          {students.loading && <ChartSkeleton height={300} />}
          {grouped && (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={grouped.byStudytime} margin={{ left: -16 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={chartColors.grid} vertical={false} />
                <XAxis dataKey="level" tick={axisTickStyle} axisLine={{ stroke: chartColors.grid }} tickLine={false} />
                <YAxis tick={axisTickStyle} axisLine={false} tickLine={false} domain={[0, 20]} />
                <RechartsTooltip content={<ChartTooltip />} cursor={{ fill: "var(--color-border)", opacity: 0.3 }} />
                <Bar dataKey="avg_grade" name="Avg Grade" fill={chartColors.accent} radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </ChartCard>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-2">
        <ChartCard title="Average Grade by Parental Education" description="Average of mother's and father's education level (0–4).">
          {students.loading && <ChartSkeleton height={260} />}
          {grouped && (
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={grouped.byParentEdu} margin={{ left: -16 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={chartColors.grid} vertical={false} />
                <XAxis dataKey="level" tick={axisTickStyle} axisLine={{ stroke: chartColors.grid }} tickLine={false} />
                <YAxis tick={axisTickStyle} axisLine={false} tickLine={false} domain={[0, 20]} />
                <RechartsTooltip content={<ChartTooltip />} cursor={{ fill: "var(--color-border)", opacity: 0.3 }} />
                <Bar dataKey="avg_grade" name="Avg Grade" fill={chartColors.teal} radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </ChartCard>

        <Card>
          <CardHeader>
            <CardTitle>Reading the Data</CardTitle>
          </CardHeader>
          <CardContent className="pt-3 text-sm leading-relaxed text-[var(--color-text-secondary)]">
            These are statistical associations in a historical dataset of Portuguese secondary students, not causal
            relationships. Use them to understand model behavior and guide human review — never as a standalone basis
            for decisions about an individual student.
          </CardContent>
        </Card>
      </div>

      <div className="mt-4">
        <Card>
          <CardHeader>
            <CardTitle>Full Student Dataset</CardTitle>
          </CardHeader>
          <CardContent className="pt-3">
            <StudentTable pageSize={10} />
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
