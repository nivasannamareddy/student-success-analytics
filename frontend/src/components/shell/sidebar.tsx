import { NavLink } from "react-router-dom"
import { ChevronsLeft, ChevronsRight, GraduationCap } from "lucide-react"
import { navGroups } from "@/lib/nav"
import { cn } from "@/lib/utils"
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip"

interface SidebarProps {
  collapsed: boolean
  onToggle: () => void
  className?: string
  onNavigate?: () => void
  footerLabel?: string
}

export function Sidebar({ collapsed, onToggle, className, onNavigate, footerLabel = "Collapse" }: SidebarProps) {
  return (
    <aside
      className={cn(
        "flex h-full flex-col border-r border-[var(--color-border)] bg-[var(--color-sidebar)] transition-[width] duration-200",
        collapsed ? "w-[68px]" : "w-[264px]",
        className
      )}
    >
      <div className={cn("flex h-14 items-center gap-2 border-b border-[var(--color-border)] px-4", collapsed && "justify-center px-0")}>
        <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-[var(--radius-sm)] bg-[var(--color-accent)] text-white">
          <GraduationCap className="h-4 w-4" />
        </div>
        {!collapsed && (
          <span className="text-sm font-semibold tracking-tight text-[var(--color-text-primary)]">
            Cohort<span className="text-[var(--color-accent)]">IQ</span>
          </span>
        )}
      </div>

      <nav className="flex-1 overflow-y-auto scrollbar-thin px-2 py-3">
        {navGroups.map((group) => (
          <div key={group.label} className="mb-4">
            {!collapsed && (
              <p className="px-2 pb-1.5 text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-secondary)]">
                {group.label}
              </p>
            )}
            <div className="flex flex-col gap-0.5">
              {group.items.map((item) => {
                const link = (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.to === "/"}
                    onClick={onNavigate}
                    className={({ isActive }) =>
                      cn(
                        "group relative flex items-center gap-2.5 rounded-[var(--radius-sm)] px-2.5 py-2 text-sm font-medium transition-colors",
                        collapsed && "justify-center px-0",
                        isActive
                          ? "bg-[var(--color-accent)]/10 text-[var(--color-accent)]"
                          : "text-[var(--color-text-secondary)] hover:bg-[color-mix(in_srgb,var(--color-border)_40%,transparent)] hover:text-[var(--color-text-primary)]"
                      )
                    }
                  >
                    {({ isActive }) => (
                      <>
                        {isActive && (
                          <span className="absolute left-0 top-1/2 h-4 w-0.5 -translate-y-1/2 rounded-full bg-[var(--color-accent)]" />
                        )}
                        <item.icon className="h-4 w-4 shrink-0" />
                        {!collapsed && <span className="truncate">{item.shortLabel ?? item.label}</span>}
                      </>
                    )}
                  </NavLink>
                )
                if (collapsed) {
                  return (
                    <Tooltip key={item.to} delayDuration={200}>
                      <TooltipTrigger asChild>{link}</TooltipTrigger>
                      <TooltipContent side="right">{item.label}</TooltipContent>
                    </Tooltip>
                  )
                }
                return link
              })}
            </div>
          </div>
        ))}
      </nav>

      <div className="border-t border-[var(--color-border)] p-2">
        <button
          onClick={onToggle}
          className={cn(
            "flex w-full items-center gap-2 rounded-[var(--radius-sm)] px-2.5 py-2 text-xs font-medium text-[var(--color-text-secondary)] hover:bg-[color-mix(in_srgb,var(--color-border)_40%,transparent)] hover:text-[var(--color-text-primary)]",
            collapsed && "justify-center px-0"
          )}
        >
          {collapsed ? <ChevronsRight className="h-4 w-4" /> : <ChevronsLeft className="h-4 w-4" />}
          {!collapsed && footerLabel}
        </button>
      </div>
    </aside>
  )
}
