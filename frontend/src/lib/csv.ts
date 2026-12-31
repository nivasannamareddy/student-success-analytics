export function parseCsv(text: string): { headers: string[]; rows: string[][] } {
  const lines = text.replace(/\r\n/g, "\n").split("\n").filter((l) => l.trim().length > 0)
  if (!lines.length) return { headers: [], rows: [] }
  const headers = lines[0].split(",").map((h) => h.trim())
  const rows = lines.slice(1).map((line) => line.split(",").map((cell) => cell.trim()))
  return { headers, rows }
}

export function rowsToRecords(headers: string[], rows: string[][], numericColumns: Set<string>): Record<string, unknown>[] {
  return rows.map((row) => {
    const record: Record<string, unknown> = {}
    headers.forEach((header, i) => {
      const raw = row[i] ?? ""
      record[header] = numericColumns.has(header) && raw !== "" ? Number(raw) : raw
    })
    return record
  })
}

export function recordsToCsv(records: Record<string, unknown>[]): string {
  if (!records.length) return ""
  const headers = Object.keys(records[0])
  const lines = [headers.join(",")]
  for (const record of records) {
    lines.push(headers.map((h) => String(record[h] ?? "")).join(","))
  }
  return lines.join("\n")
}

export function downloadTextFile(filename: string, content: string, mime = "text/csv;charset=utf-8;") {
  const blob = new Blob([content], { type: mime })
  const url = URL.createObjectURL(blob)
  const a = document.createElement("a")
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}
