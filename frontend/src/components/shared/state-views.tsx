import { AlertTriangle, Inbox } from "lucide-react"
import { Skeleton } from "@/components/ui/skeleton"

export function EmptyState({ title, description }: { title: string; description?: string }) {
  return (
    <div className="flex flex-col items-center justify-center gap-2 rounded-[var(--radius-lg)] border border-dashed border-[var(--color-border)] py-12 text-center">
      <Inbox className="h-6 w-6 text-[var(--color-text-secondary)]" />
      <p className="text-sm font-medium text-[var(--color-text-primary)]">{title}</p>
      {description && <p className="max-w-sm text-xs text-[var(--color-text-secondary)]">{description}</p>}
    </div>
  )
}

export function ErrorState({ message }: { message: string }) {
  return (
    <div className="flex flex-col items-center justify-center gap-2 rounded-[var(--radius-lg)] border border-[var(--color-critical)]/30 bg-[var(--color-critical)]/5 py-12 text-center">
      <AlertTriangle className="h-6 w-6 text-[var(--color-critical)]" />
      <p className="text-sm font-medium text-[var(--color-critical)]">Something went wrong</p>
      <p className="max-w-sm text-xs text-[var(--color-text-secondary)]">{message}</p>
    </div>
  )
}

export function ChartSkeleton({ height = 280 }: { height?: number }) {
  return <Skeleton style={{ height }} className="w-full" />
}

export function CardGridSkeleton({ count = 4 }: { count?: number }) {
  return (
    <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
      {Array.from({ length: count }).map((_, i) => (
        <Skeleton key={i} className="h-24 w-full" />
      ))}
    </div>
  )
}
