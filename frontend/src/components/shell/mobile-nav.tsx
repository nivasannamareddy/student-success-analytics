import * as DialogPrimitive from "@radix-ui/react-dialog"
import { Sidebar } from "@/components/shell/sidebar"

export function MobileNav({ open, onOpenChange }: { open: boolean; onOpenChange: (open: boolean) => void }) {
  return (
    <DialogPrimitive.Root open={open} onOpenChange={onOpenChange}>
      <DialogPrimitive.Portal>
        <DialogPrimitive.Overlay className="fixed inset-0 z-50 bg-black/40 md:hidden" />
        <DialogPrimitive.Content className="fixed inset-y-0 left-0 z-50 h-full w-[260px] outline-none md:hidden">
          <DialogPrimitive.Title className="sr-only">Navigation</DialogPrimitive.Title>
          <Sidebar
            collapsed={false}
            onToggle={() => onOpenChange(false)}
            className="w-full"
            onNavigate={() => onOpenChange(false)}
            footerLabel="Close"
          />
        </DialogPrimitive.Content>
      </DialogPrimitive.Portal>
    </DialogPrimitive.Root>
  )
}
