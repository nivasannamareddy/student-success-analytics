import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "@/lib/utils"

const badgeVariants = cva(
  "inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium leading-4",
  {
    variants: {
      variant: {
        default: "border-transparent bg-[var(--color-accent)]/10 text-[var(--color-accent)]",
        secondary: "border-[var(--color-border)] bg-transparent text-[var(--color-text-secondary)]",
        success: "border-transparent bg-[var(--color-success)]/12 text-[var(--color-success)]",
        warning: "border-transparent bg-[var(--color-warning)]/14 text-[var(--color-warning)]",
        critical: "border-transparent bg-[var(--color-critical)]/12 text-[var(--color-critical)]",
        outline: "border-[var(--color-border)] text-[var(--color-text-primary)]",
      },
    },
    defaultVariants: { variant: "default" },
  }
)

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, ...props }: BadgeProps) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />
}

export { Badge, badgeVariants }
