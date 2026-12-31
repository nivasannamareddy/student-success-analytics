import { Link } from "react-router-dom"
import { Button } from "@/components/ui/button"

export default function NotFound() {
  return (
    <div className="flex flex-col items-center justify-center gap-3 py-24 text-center">
      <p className="text-5xl font-semibold tracking-tight text-[var(--color-text-primary)]">404</p>
      <p className="text-sm text-[var(--color-text-secondary)]">This page doesn't exist.</p>
      <Button asChild size="sm">
        <Link to="/">Back to Overview</Link>
      </Button>
    </div>
  )
}
