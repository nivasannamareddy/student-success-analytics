import { Toaster as Sonner } from "sonner"

function Toaster(props: React.ComponentProps<typeof Sonner>) {
  return (
    <Sonner
      className="toaster group"
      toastOptions={{
        classNames: {
          toast:
            "group toast rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface)] text-[var(--color-text-primary)] shadow-lg text-sm",
          description: "text-[var(--color-text-secondary)]",
          actionButton: "bg-[var(--color-accent)] text-white",
          cancelButton: "bg-[var(--color-border)]",
        },
      }}
      {...props}
    />
  )
}

export { Toaster }
