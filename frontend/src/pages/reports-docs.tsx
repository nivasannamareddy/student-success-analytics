import * as React from "react"
import ReactMarkdown from "react-markdown"
import remarkGfm from "remark-gfm"
import { FileText, Download, ExternalLink } from "lucide-react"
import { PageHeader } from "@/components/shared/page-header"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { ErrorState, EmptyState } from "@/components/shared/state-views"
import { Skeleton } from "@/components/ui/skeleton"
import { useAsync } from "@/hooks/use-async"
import { api, type DocMeta } from "@/lib/api"

const downloads = [
  { label: "Executive Summary (PDF)", path: "Executive_Summary.pdf" },
  { label: "Technical Project Report (PDF)", path: "Technical_Project_Report.pdf" },
  { label: "Technical Project Report (DOCX)", path: "Technical_Project_Report.docx" },
]

export default function ReportsDocs() {
  const docs = useAsync(() => api.docsList(), [])
  const [activeDoc, setActiveDoc] = React.useState<DocMeta | null>(null)
  const [content, setContent] = React.useState<string | null>(null)
  const [loadingContent, setLoadingContent] = React.useState(false)

  function openDoc(doc: DocMeta) {
    setActiveDoc(doc)
    setContent(null)
    setLoadingContent(true)
    api
      .docContent(doc.id)
      .then((res) => setContent(res.content))
      .catch(() => setContent("Failed to load document content."))
      .finally(() => setLoadingContent(false))
  }

  return (
    <div>
      <PageHeader
        title="Reports & Documentation"
        description="Project documentation, model/data cards, and downloadable reports — generated directly from the repository."
      />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Documentation</CardTitle>
            <CardDescription>Click a document to view its full content.</CardDescription>
          </CardHeader>
          <CardContent className="pt-3">
            {docs.error && <ErrorState message={docs.error} />}
            {docs.loading && (
              <div className="flex flex-col gap-2">
                {Array.from({ length: 6 }).map((_, i) => (
                  <Skeleton key={i} className="h-10 w-full" />
                ))}
              </div>
            )}
            {docs.data && !docs.data.length && <EmptyState title="No documentation found" />}
            <div className="flex flex-col divide-y divide-[var(--color-border)]">
              {docs.data?.map((doc) => (
                <button
                  key={doc.id}
                  onClick={() => doc.available && openDoc(doc)}
                  disabled={!doc.available}
                  className="flex items-center justify-between gap-3 py-3 text-left disabled:opacity-40"
                >
                  <div className="flex items-center gap-2.5">
                    <FileText className="h-4 w-4 shrink-0 text-[var(--color-accent)]" />
                    <div>
                      <p className="text-sm font-medium text-[var(--color-text-primary)]">{doc.title}</p>
                      <p className="text-xs text-[var(--color-text-secondary)]">{doc.description}</p>
                    </div>
                  </div>
                  <ExternalLink className="h-3.5 w-3.5 shrink-0 text-[var(--color-text-secondary)]" />
                </button>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Downloadable Reports</CardTitle>
            <CardDescription>Generated artifacts from the training and evaluation pipeline.</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-2 pt-3">
            {downloads.map((d) => (
              <Button key={d.path} variant="secondary" size="sm" className="justify-start" asChild>
                <a href={api.reportUrl(d.path)} target="_blank" rel="noreferrer">
                  <Download className="h-3.5 w-3.5" /> {d.label}
                </a>
              </Button>
            ))}
          </CardContent>
        </Card>
      </div>

      <Dialog open={!!activeDoc} onOpenChange={(open) => !open && setActiveDoc(null)}>
        <DialogContent className="max-h-[85vh] max-w-3xl overflow-y-auto">
          <DialogHeader>
            <DialogTitle>{activeDoc?.title}</DialogTitle>
          </DialogHeader>
          {loadingContent && (
            <div className="flex flex-col gap-2">
              {Array.from({ length: 8 }).map((_, i) => (
                <Skeleton key={i} className="h-4 w-full" />
              ))}
            </div>
          )}
          {!loadingContent && content && (
            <div className="prose prose-sm max-w-none text-[var(--color-text-primary)] prose-headings:text-[var(--color-text-primary)] prose-a:text-[var(--color-accent)] prose-code:text-[var(--color-accent)]">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{content}</ReactMarkdown>
            </div>
          )}
        </DialogContent>
      </Dialog>
    </div>
  )
}
