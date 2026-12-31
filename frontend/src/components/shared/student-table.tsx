import * as React from "react"
import { Search, ChevronLeft, ChevronRight, Download } from "lucide-react"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Skeleton } from "@/components/ui/skeleton"
import { EmptyState, ErrorState } from "@/components/shared/state-views"
import { api, type StudentRecord } from "@/lib/api"

function toCsv(rows: StudentRecord[]): string {
  if (!rows.length) return ""
  const headers = Object.keys(rows[0])
  const lines = [headers.join(",")]
  for (const row of rows) {
    lines.push(headers.map((h) => String((row as unknown as Record<string, unknown>)[h] ?? "")).join(","))
  }
  return lines.join("\n")
}

function downloadCsv(filename: string, csv: string) {
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" })
  const url = URL.createObjectURL(blob)
  const a = document.createElement("a")
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

export function StudentTable({ pageSize = 10 }: { pageSize?: number }) {
  const [page, setPage] = React.useState(1)
  const [search, setSearch] = React.useState("")
  const [subject, setSubject] = React.useState<string>("all")
  const [atRisk, setAtRisk] = React.useState<string>("all")
  const [data, setData] = React.useState<{ total: number; records: StudentRecord[] } | null>(null)
  const [loading, setLoading] = React.useState(true)
  const [error, setError] = React.useState<string | null>(null)

  React.useEffect(() => {
    let cancelled = false
    setLoading(true)
    api
      .students({
        page,
        pageSize,
        subject: subject === "all" ? undefined : subject,
        atRisk: atRisk === "all" ? undefined : Number(atRisk),
        search: search || undefined,
      })
      .then((res) => !cancelled && setData(res))
      .catch((err: Error) => !cancelled && setError(err.message))
      .finally(() => !cancelled && setLoading(false))
    return () => {
      cancelled = true
    }
  }, [page, pageSize, subject, atRisk, search])

  const totalPages = data ? Math.max(1, Math.ceil(data.total / pageSize)) : 1

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-2">
        <div className="relative flex-1 min-w-[180px]">
          <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-[var(--color-text-secondary)]" />
          <Input
            placeholder="Search school, job, subject…"
            className="pl-8 h-8 text-xs"
            value={search}
            onChange={(e) => {
              setPage(1)
              setSearch(e.target.value)
            }}
          />
        </div>
        <Select
          value={subject}
          onValueChange={(v) => {
            setPage(1)
            setSubject(v)
          }}
        >
          <SelectTrigger className="h-8 w-[130px] text-xs">
            <SelectValue placeholder="Subject" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All subjects</SelectItem>
            <SelectItem value="math">Math</SelectItem>
            <SelectItem value="portuguese">Portuguese</SelectItem>
          </SelectContent>
        </Select>
        <Select
          value={atRisk}
          onValueChange={(v) => {
            setPage(1)
            setAtRisk(v)
          }}
        >
          <SelectTrigger className="h-8 w-[130px] text-xs">
            <SelectValue placeholder="Risk status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All students</SelectItem>
            <SelectItem value="1">At-risk only</SelectItem>
            <SelectItem value="0">Not at-risk</SelectItem>
          </SelectContent>
        </Select>
        <Button
          variant="secondary"
          size="sm"
          className="h-8 text-xs"
          disabled={!data?.records.length}
          onClick={() => data && downloadCsv("student_records.csv", toCsv(data.records))}
        >
          <Download className="h-3.5 w-3.5" /> Export
        </Button>
      </div>

      {error && <ErrorState message={error} />}

      {!error && (
        <div className="rounded-[var(--radius-lg)] border border-[var(--color-border)]">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>School</TableHead>
                <TableHead>Subject</TableHead>
                <TableHead>Age</TableHead>
                <TableHead>Sex</TableHead>
                <TableHead>Studytime</TableHead>
                <TableHead>Failures</TableHead>
                <TableHead>Absences</TableHead>
                <TableHead>G3</TableHead>
                <TableHead>Status</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading &&
                Array.from({ length: pageSize }).map((_, i) => (
                  <TableRow key={i}>
                    {Array.from({ length: 9 }).map((__, j) => (
                      <TableCell key={j}>
                        <Skeleton className="h-4 w-12" />
                      </TableCell>
                    ))}
                  </TableRow>
                ))}
              {!loading &&
                data?.records.map((row) => (
                  <TableRow key={row.record_id}>
                    <TableCell>{row.school}</TableCell>
                    <TableCell className="capitalize">{row.subject}</TableCell>
                    <TableCell>{row.age}</TableCell>
                    <TableCell>{row.sex}</TableCell>
                    <TableCell>{row.studytime}</TableCell>
                    <TableCell>{row.failures}</TableCell>
                    <TableCell>{row.absences}</TableCell>
                    <TableCell className="font-medium">{row.G3}</TableCell>
                    <TableCell>
                      {row.at_risk ? <Badge variant="critical">At-risk</Badge> : <Badge variant="success">On-track</Badge>}
                    </TableCell>
                  </TableRow>
                ))}
            </TableBody>
          </Table>
          {!loading && !data?.records.length && <EmptyState title="No matching students" description="Try adjusting your filters." />}
        </div>
      )}

      {data && data.total > 0 && (
        <div className="flex items-center justify-between text-xs text-[var(--color-text-secondary)]">
          <span>
            Showing {(page - 1) * pageSize + 1}–{Math.min(page * pageSize, data.total)} of {data.total}
          </span>
          <div className="flex items-center gap-1">
            <Button variant="outline" size="icon" className="h-7 w-7" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
              <ChevronLeft className="h-3.5 w-3.5" />
            </Button>
            <span className="px-2">
              {page} / {totalPages}
            </span>
            <Button
              variant="outline"
              size="icon"
              className="h-7 w-7"
              disabled={page >= totalPages}
              onClick={() => setPage((p) => p + 1)}
            >
              <ChevronRight className="h-3.5 w-3.5" />
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}
