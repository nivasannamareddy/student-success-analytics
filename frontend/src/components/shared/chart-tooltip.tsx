interface ChartTooltipProps {
  active?: boolean
  label?: string | number
  payload?: { name?: string; value?: number | string; color?: string; dataKey?: string }[]
  formatter?: (value: number | string, name?: string) => string
}

export function ChartTooltip({ active, label, payload, formatter }: ChartTooltipProps) {
  if (!active || !payload?.length) return null
  return (
    <div className="rounded-[var(--radius-sm)] border border-[var(--color-border)] bg-[var(--color-surface)] px-3 py-2 text-xs shadow-lg">
      {label !== undefined && <p className="mb-1 font-medium text-[var(--color-text-primary)]">{label}</p>}
      <div className="flex flex-col gap-0.5">
        {payload.map((item, idx) => (
          <div key={idx} className="flex items-center gap-1.5 text-[var(--color-text-secondary)]">
            <span className="h-2 w-2 shrink-0 rounded-full" style={{ backgroundColor: item.color }} />
            <span>{item.name ?? item.dataKey}:</span>
            <span className="font-medium text-[var(--color-text-primary)]">
              {item.value !== undefined ? (formatter ? formatter(item.value, item.name) : item.value) : "—"}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}
