import type { LucideIcon } from "lucide-react"
import { cn } from "@/lib/utils"
import { Card } from "@/components/ui/card"

export function KpiCard({
  label,
  value,
  context,
  icon: Icon,
  tone = "default",
  className,
}: {
  label: string
  value: string
  context?: string
  icon?: LucideIcon
  tone?: "default" | "success" | "warning" | "critical"
  className?: string
}) {
  const toneColor = {
    default: "text-[var(--color-accent)] bg-[var(--color-accent)]/10",
    success: "text-[var(--color-success)] bg-[var(--color-success)]/10",
    warning: "text-[var(--color-warning)] bg-[var(--color-warning)]/10",
    critical: "text-[var(--color-critical)] bg-[var(--color-critical)]/10",
  }[tone]

  return (
    <Card className={cn("flex flex-col gap-3 p-4", className)}>
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-[var(--color-text-secondary)]">{label}</span>
        {Icon && (
          <span className={cn("flex h-7 w-7 items-center justify-center rounded-[var(--radius-sm)]", toneColor)}>
            <Icon className="h-3.5 w-3.5" />
          </span>
        )}
      </div>
      <span className="text-2xl font-semibold tracking-tight text-[var(--color-text-primary)]">{value}</span>
      {context && <span className="text-xs text-[var(--color-text-secondary)]">{context}</span>}
    </Card>
  )
}
