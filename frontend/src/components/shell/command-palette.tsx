import { useNavigate } from "react-router-dom"
import { Sun, Moon } from "lucide-react"
import { CommandDialog, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from "@/components/ui/command"
import { navGroups } from "@/lib/nav"
import { useTheme } from "@/context/theme-context"

export function CommandPalette({ open, onOpenChange }: { open: boolean; onOpenChange: (open: boolean) => void }) {
  const navigate = useNavigate()
  const { toggleTheme } = useTheme()

  const runAndClose = (fn: () => void) => {
    fn()
    onOpenChange(false)
  }

  return (
    <CommandDialog open={open} onOpenChange={onOpenChange}>
      <CommandInput placeholder="Search pages, students, actions..." />
      <CommandList>
        <CommandEmpty>No results found.</CommandEmpty>
        {navGroups.map((group) => (
          <CommandGroup key={group.label} heading={group.label}>
            {group.items.map((item) => (
              <CommandItem
                key={item.to}
                value={`${item.label} ${item.keywords ?? ""}`}
                onSelect={() => runAndClose(() => navigate(item.to))}
              >
                <item.icon className="h-4 w-4 text-[var(--color-text-secondary)]" />
                {item.label}
              </CommandItem>
            ))}
          </CommandGroup>
        ))}
        <CommandGroup heading="Preferences">
          <CommandItem value="toggle theme dark light" onSelect={() => runAndClose(toggleTheme)}>
            <Sun className="h-4 w-4 text-[var(--color-text-secondary)] dark:hidden" />
            <Moon className="hidden h-4 w-4 text-[var(--color-text-secondary)] dark:block" />
            Toggle light / dark theme
          </CommandItem>
        </CommandGroup>
      </CommandList>
    </CommandDialog>
  )
}
