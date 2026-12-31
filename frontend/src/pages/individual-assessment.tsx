import * as React from "react"
import { toast } from "sonner"
import { Loader2, Sparkles, ShieldAlert } from "lucide-react"
import { PageHeader } from "@/components/shared/page-header"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Label } from "@/components/ui/label"
import { Input } from "@/components/ui/input"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Separator } from "@/components/ui/separator"
import { ErrorState, EmptyState } from "@/components/shared/state-views"
import { useScenario } from "@/context/scenario-context"
import { api, type PredictionResult } from "@/lib/api"
import { assessmentSections, baseFields, laterStageFields, defaultValues, type FieldDef } from "@/lib/assessment-fields"

const priorityTone: Record<string, "success" | "default" | "warning" | "critical"> = {
  Low: "success",
  Moderate: "default",
  High: "warning",
  Critical: "critical",
}

export default function IndividualAssessment() {
  const { scenario } = useScenario()
  const [values, setValues] = React.useState<Record<string, string | number>>(defaultValues)
  const [result, setResult] = React.useState<PredictionResult | null>(null)
  const [contributions, setContributions] = React.useState<{ feature: string; shap_value: number; direction: string }[] | null>(null)
  const [loading, setLoading] = React.useState(false)
  const [error, setError] = React.useState<string | null>(null)

  const fields = React.useMemo(
    () => (scenario === "later_stage" ? [...baseFields, ...laterStageFields] : baseFields),
    [scenario]
  )

  function updateField(name: string, value: string | number) {
    setValues((prev) => ({ ...prev, [name]: value }))
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const payload: Record<string, unknown> = { ...values }
      const res = await api.predict(scenario, payload)
      setResult(res)
      setContributions(null)
      toast.success("Assessment complete")
      api
        .explain(scenario, payload)
        .then((exp) => setContributions(exp.contributions))
        .catch(() => setContributions(null))
    } catch (err) {
      setError((err as Error).message)
      toast.error("Assessment failed")
    } finally {
      setLoading(false)
    }
  }

  function renderField(field: FieldDef) {
    if (field.type === "select") {
      return (
        <Select value={String(values[field.name] ?? "")} onValueChange={(v) => updateField(field.name, v)}>
          <SelectTrigger>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {field.options?.map((opt) => (
              <SelectItem key={opt.value} value={opt.value}>
                {opt.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )
    }
    return (
      <Input
        type="number"
        min={field.min}
        max={field.max}
        value={values[field.name] ?? ""}
        onChange={(e) => updateField(field.name, e.target.valueAsNumber || 0)}
      />
    )
  }

  const probabilityPct = result ? Math.round(result.probability_at_risk * 100) : 0

  return (
    <div>
      <PageHeader
        title="Individual Student Assessment"
        description="Structured risk assessment workspace — enter a student profile to generate a decision-support estimate with explanations."
      />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <form onSubmit={handleSubmit} className="flex flex-col gap-4 lg:col-span-2">
          {assessmentSections.map((section) => {
            const sectionFields = fields.filter((f) => f.section === section)
            if (!sectionFields.length) return null
            return (
              <Card key={section}>
                <CardHeader>
                  <CardTitle>{section}</CardTitle>
                </CardHeader>
                <CardContent className="grid grid-cols-1 gap-4 pt-3 sm:grid-cols-2 lg:grid-cols-3">
                  {sectionFields.map((field) => (
                    <div key={field.name} className="flex flex-col gap-1.5">
                      <Label htmlFor={field.name}>{field.label}</Label>
                      {renderField(field)}
                      {field.help && <span className="text-[10px] text-[var(--color-text-secondary)]">{field.help}</span>}
                    </div>
                  ))}
                </CardContent>
              </Card>
            )
          })}

          <Button type="submit" size="lg" disabled={loading} className="self-start">
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
            Generate Assessment
          </Button>
        </form>

        <div className="lg:sticky lg:top-4 lg:self-start">
          <Card>
            <CardHeader>
              <CardTitle>Assessment Result</CardTitle>
              <CardDescription>Scenario: {scenario === "early_stage" ? "Early-stage" : "Later-stage"}</CardDescription>
            </CardHeader>
            <CardContent className="pt-2">
              {error && <ErrorState message={error} />}
              {!error && !result && (
                <EmptyState title="No assessment yet" description="Fill in the form and generate an assessment to see results here." />
              )}
              {result && (
                <div className="flex flex-col gap-4">
                  <div>
                    <div className="flex items-baseline justify-between">
                      <span className="text-xs text-[var(--color-text-secondary)]">Probability at-risk</span>
                      <span className="text-2xl font-semibold text-[var(--color-text-primary)]">{probabilityPct}%</span>
                    </div>
                    <Progress
                      value={probabilityPct}
                      className="mt-2"
                      indicatorClassName={
                        probabilityPct >= 75
                          ? "bg-[var(--color-critical)]"
                          : probabilityPct >= 50
                            ? "bg-[var(--color-warning)]"
                            : "bg-[var(--color-success)]"
                      }
                    />
                  </div>

                  <div className="flex items-center justify-between">
                    <span className="text-xs text-[var(--color-text-secondary)]">Support priority</span>
                    <Badge variant={priorityTone[result.support_priority] ?? "default"}>{result.support_priority}</Badge>
                  </div>

                  <Separator />

                  {contributions && contributions.length > 0 && (
                    <div>
                      <p className="mb-2 text-xs font-medium text-[var(--color-text-primary)]">Top contributing factors</p>
                      <ul className="flex flex-col gap-1.5">
                        {contributions.map((c, i) => (
                          <li key={i} className="flex items-center justify-between text-xs">
                            <span className="text-[var(--color-text-secondary)]">{c.feature.replace(/^(numerical|categorical)__/, "")}</span>
                            <Badge variant={c.shap_value > 0 ? "critical" : "success"}>{c.direction}</Badge>
                          </li>
                        ))}
                      </ul>
                      <Separator className="mt-3" />
                    </div>
                  )}

                  <div>
                    <p className="mb-2 flex items-center gap-1.5 text-xs font-medium text-[var(--color-text-primary)]">
                      <ShieldAlert className="h-3.5 w-3.5" /> Suggested options for staff review
                    </p>
                    <ul className="flex flex-col gap-2">
                      {result.suggested_support_options.map((opt, i) => (
                        <li
                          key={i}
                          className="rounded-[var(--radius-sm)] border border-[var(--color-border)] bg-[var(--color-bg)] px-3 py-2 text-xs text-[var(--color-text-secondary)]"
                        >
                          {opt}
                        </li>
                      ))}
                    </ul>
                  </div>

                  <p className="text-[11px] leading-relaxed text-[var(--color-text-secondary)]">
                    This is a statistical estimate for human review — not an automated or disciplinary decision.
                  </p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
