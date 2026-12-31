import { useLocation } from "react-router-dom"
import { Search, Sun, Moon, Menu, ChevronRight } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { useTheme } from "@/context/theme-context"
import { useScenario } from "@/context/scenario-context"
import { allNavItems } from "@/lib/nav"

export function Topbar({ onOpenPalette, onOpenMobileNav }: { onOpenPalette: () => void; onOpenMobileNav: () => void }) {
  const location = useLocation()
  const { theme, toggleTheme } = useTheme()
  const { scenario, setScenario } = useScenario()

  const current = allNavItems.find((item) => (item.to === "/" ? location.pathname === "/" : location.pathname.startsWith(item.to)))

  return (
    <header className="flex h-14 shrink-0 items-center gap-3 border-b border-[var(--color-border)] bg-[var(--color-surface)]/80 px-4 backdrop-blur-sm">
      <Button variant="ghost" size="icon" className="md:hidden" onClick={onOpenMobileNav}>
        <Menu className="h-4 w-4" />
      </Button>

      <div className="hidden items-center gap-1.5 text-sm text-[var(--color-text-secondary)] lg:flex">
        <span>CohortIQ</span>
        {current && (
          <>
            <ChevronRight className="h-3.5 w-3.5" />
            <span className="font-medium text-[var(--color-text-primary)]">{current.label}</span>
          </>
        )}
      </div>

      <div className="flex-1" />

      <Select value={scenario} onValueChange={(v) => setScenario(v as typeof scenario)}>
        <SelectTrigger className="h-8 w-[108px] text-xs sm:w-[180px]">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="early_stage">Early-stage</SelectItem>
          <SelectItem value="later_stage">Later-stage</SelectItem>
        </SelectContent>
      </Select>

      <button
        onClick={onOpenPalette}
        className="flex items-center gap-2 rounded-[var(--radius-sm)] border border-[var(--color-border)] bg-[var(--color-bg)] px-2.5 py-1.5 text-xs text-[var(--color-text-secondary)] hover:border-[var(--color-accent)]/40"
      >
        <Search className="h-3.5 w-3.5" />
        <span className="hidden lg:inline">Search</span>
        <kbd className="hidden rounded border border-[var(--color-border)] bg-[var(--color-surface)] px-1 font-mono text-[10px] lg:ml-2 lg:inline">⌘K</kbd>
      </button>

      <Button variant="ghost" size="icon" onClick={toggleTheme} aria-label="Toggle theme">
        {theme === "light" ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}
      </Button>
    </header>
  )
}
