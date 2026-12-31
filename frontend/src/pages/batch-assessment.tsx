import * as React from "react"
import { toast } from "sonner"
import { UploadCloud, FileSpreadsheet, Download, Loader2, X, CheckCircle2 } from "lucide-react"
import { PageHeader } from "@/components/shared/page-header"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { ErrorState, EmptyState } from "@/components/shared/state-views"
import { KpiCard } from "@/components/shared/kpi-card"
import { useScenario } from "@/context/scenario-context"
import { api } from "@/lib/api"
import { baseFields, laterStageFields } from "@/lib/assessment-fields"
import { parseCsv, rowsToRecords, recordsToCsv, downloadTextFile } from "@/lib/csv"
import { Users, AlertTriangle, Percent } from "lucide-react"

type BatchResult = {
  summary: { n_records: number; n_predicted_at_risk: number; mean_probability_at_risk: number }
  predictions: Record<string, unknown>[]
}

export default function BatchAssessment() {
  const { scenario } = useScenario()
  const [dragActive, setDragActive] = React.useState(false)
  const [fileName, setFileName] = React.useState<string | null>(null)
  const [loading, setLoading] = React.useState(false)
  const [validationError, setValidationError] = React.useState<string | null>(null)
  const [result, setResult] = React.useState<BatchResult | null>(null)
  const [search, setSearch] = React.useState("")
  const [sortDesc, setSortDesc] = React.useState(true)
  const fileInputRef = React.useRef<HTMLInputElement>(null)

  const fields = React.useMemo(
    () => (scenario === "later_stage" ? [...baseFields, ...laterStageFields] : baseFields),
    [scenario]
  )
  const numericColumns = React.useMemo(() => new Set(fields.filter((f) => f.type === "number").map((f) => f.name)), [fields])
  const requiredHeaders = React.useMemo(() => fields.map((f) => f.name), [fields])

  async function processFile(file: File) {
    setValidationError(null)
    setResult(null)
    setFileName(file.name)

    if (!file.name.toLowerCase().endsWith(".csv")) {
      setValidationError("Only .csv files are supported.")
      return
    }

    const text = await file.text()
    const { headers, rows } = parseCsv(text)

    const missing = requiredHeaders.filter((h) => !headers.includes(h))
    if (missing.length) {
      setValidationError(`Uploaded file is missing required columns: ${missing.join(", ")}`)
      return
    }
    if (!rows.length) {
      setValidationError("The uploaded file has no data rows.")
      return
    }

    const records = rowsToRecords(headers, rows, numericColumns)

    setLoading(true)
    try {
      const res = await api.predictBatch(scenario, records)
      setResult(res)
      toast.success(`Scored ${res.summary.n_records} records`)
    } catch (err) {
      setValidationError((err as Error).message)
      toast.error("Batch scoring failed")
    } finally {
      setLoading(false)
    }
  }

  function onDrop(e: React.DragEvent) {
    e.preventDefault()
    setDragActive(false)
    const file = e.dataTransfer.files?.[0]
    if (file) processFile(file)
  }

  const filteredPredictions = React.useMemo(() => {
    if (!result) return []
    let rows = result.predictions
    if (search) {
      const needle = search.toLowerCase()
      rows = rows.filter((r) => JSON.stringify(r).toLowerCase().includes(needle))
    }
    rows = [...rows].sort((a, b) => {
      const av = Number(a.probability_at_risk ?? 0)
      const bv = Number(b.probability_at_risk ?? 0)
      return sortDesc ? bv - av : av - bv
    })
    return rows
  }, [result, search, sortDesc])

  return (
    <div>
      <PageHeader
        title="Batch Assessment"
        description="Upload a CSV of student records to score an entire roster at once using the same pipeline as individual assessments."
        actions={
          <Button
            variant="secondary"
            size="sm"
            onClick={() => window.open(api.sampleUrl(`${scenario}_batch_template.csv`), "_blank")}
          >
            <Download className="h-3.5 w-3.5" /> Download CSV Template
          </Button>
        }
      />

      <Card>
        <CardContent className="pt-5">
          <div
            onDragOver={(e) => {
              e.preventDefault()
              setDragActive(true)
            }}
            onDragLeave={() => setDragActive(false)}
            onDrop={onDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`flex cursor-pointer flex-col items-center justify-center gap-2 rounded-[var(--radius-lg)] border-2 border-dashed px-6 py-10 text-center transition-colors ${
              dragActive ? "border-[var(--color-accent)] bg-[var(--color-accent)]/5" : "border-[var(--color-border)]"
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".csv"
              className="hidden"
              onChange={(e) => e.target.files?.[0] && processFile(e.target.files[0])}
            />
            {loading ? (
              <Loader2 className="h-7 w-7 animate-spin text-[var(--color-accent)]" />
            ) : (
              <UploadCloud className="h-7 w-7 text-[var(--color-text-secondary)]" />
            )}
            <p className="text-sm font-medium text-[var(--color-text-primary)]">
              {fileName ? fileName : "Drag and drop a CSV file, or click to browse"}
            </p>
            <p className="text-xs text-[var(--color-text-secondary)]">
              Must match the {scenario === "early_stage" ? "early-stage" : "later-stage"} schema — download the template above to see required columns.
            </p>
            {fileName && !loading && (
              <Button
                variant="ghost"
                size="sm"
                className="mt-1"
                onClick={(e) => {
                  e.stopPropagation()
                  setFileName(null)
                  setResult(null)
                  setValidationError(null)
                }}
              >
                <X className="h-3.5 w-3.5" /> Clear
              </Button>
            )}
          </div>

          {validationError && (
            <div className="mt-4">
              <ErrorState message={validationError} />
            </div>
          )}
        </CardContent>
      </Card>

      {result && (
        <>
          <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-3">
            <KpiCard label="Records Scored" value={String(result.summary.n_records)} icon={Users} />
            <KpiCard
              label="Flagged At-Risk"
              value={String(result.summary.n_predicted_at_risk)}
              context={`${((result.summary.n_predicted_at_risk / result.summary.n_records) * 100).toFixed(1)}% of batch`}
              icon={AlertTriangle}
              tone="warning"
            />
            <KpiCard
              label="Mean Probability"
              value={`${(result.summary.mean_probability_at_risk * 100).toFixed(1)}%`}
              icon={Percent}
            />
          </div>

          <Card className="mt-4">
            <CardHeader className="flex-row items-center justify-between space-y-0">
              <CardTitle>Prediction Results</CardTitle>
              <div className="flex items-center gap-2">
                <Input
                  placeholder="Search results…"
                  className="h-8 w-[180px] text-xs"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
                <Button variant="outline" size="sm" className="h-8 text-xs" onClick={() => setSortDesc((s) => !s)}>
                  Sort by risk {sortDesc ? "↓" : "↑"}
                </Button>
                <Button
                  variant="secondary"
                  size="sm"
                  className="h-8 text-xs"
                  onClick={() => downloadTextFile("batch_predictions.csv", recordsToCsv(result.predictions))}
                >
                  <Download className="h-3.5 w-3.5" /> Download Results
                </Button>
              </div>
            </CardHeader>
            <CardContent className="pt-3">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>#</TableHead>
                    <TableHead>School</TableHead>
                    <TableHead>Age</TableHead>
                    <TableHead>Absences</TableHead>
                    <TableHead>Failures</TableHead>
                    <TableHead>Probability</TableHead>
                    <TableHead>Priority</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredPredictions.map((row, i) => (
                    <TableRow key={i}>
                      <TableCell>{i + 1}</TableCell>
                      <TableCell>{String(row.school ?? "—")}</TableCell>
                      <TableCell>{String(row.age ?? "—")}</TableCell>
                      <TableCell>{String(row.absences ?? "—")}</TableCell>
                      <TableCell>{String(row.failures ?? "—")}</TableCell>
                      <TableCell className="font-medium">{(Number(row.probability_at_risk) * 100).toFixed(1)}%</TableCell>
                      <TableCell>
                        <Badge
                          variant={
                            row.support_priority === "Critical"
                              ? "critical"
                              : row.support_priority === "High"
                                ? "warning"
                                : row.support_priority === "Low"
                                  ? "success"
                                  : "default"
                          }
                        >
                          {String(row.support_priority)}
                        </Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </>
      )}

      {!result && !validationError && (
        <div className="mt-4">
          <EmptyState
            title="No batch results yet"
            description="Upload a CSV matching the selected scenario's schema to see scored results here."
          />
        </div>
      )}

      <div className="mt-4 flex items-start gap-2 rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-bg)] p-3 text-xs text-[var(--color-text-secondary)]">
        <FileSpreadsheet className="mt-0.5 h-3.5 w-3.5 shrink-0" />
        <span>
          Only raw input columns are required — engineered features (support total, parental education average, social
          index) are computed automatically and must not be included in the upload.
        </span>
      </div>
      {result && (
        <div className="mt-2 flex items-center gap-2 text-xs text-[var(--color-success)]">
          <CheckCircle2 className="h-3.5 w-3.5" /> File validated and scored successfully.
        </div>
      )}
    </div>
  )
}
