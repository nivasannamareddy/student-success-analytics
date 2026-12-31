import { lazy, Suspense } from "react"
import { BrowserRouter, Routes, Route } from "react-router-dom"
import { ThemeProvider } from "@/context/theme-context"
import { ScenarioProvider } from "@/context/scenario-context"
import { AppShell } from "@/components/shell/app-shell"
import { Toaster } from "@/components/ui/sonner"
import { TooltipProvider } from "@/components/ui/tooltip"
import { CardGridSkeleton } from "@/components/shared/state-views"

const ExecutiveOverview = lazy(() => import("@/pages/executive-overview"))
const StudentAnalytics = lazy(() => import("@/pages/student-analytics"))
const InterventionInsights = lazy(() => import("@/pages/intervention-insights"))
const IndividualAssessment = lazy(() => import("@/pages/individual-assessment"))
const BatchAssessment = lazy(() => import("@/pages/batch-assessment"))
const ModelPerformance = lazy(() => import("@/pages/model-performance"))
const ExplainableAI = lazy(() => import("@/pages/explainable-ai"))
const FairnessAnalysis = lazy(() => import("@/pages/fairness-analysis"))
const ReportsDocs = lazy(() => import("@/pages/reports-docs"))
const NotFound = lazy(() => import("@/pages/not-found"))

function RouteFallback() {
  return (
    <div className="p-6">
      <CardGridSkeleton count={4} />
    </div>
  )
}

export default function App() {
  return (
    <ThemeProvider>
      <ScenarioProvider>
        <TooltipProvider delayDuration={150}>
          <BrowserRouter>
            <Suspense fallback={<RouteFallback />}>
              <Routes>
                <Route element={<AppShell />}>
                  <Route path="/" element={<ExecutiveOverview />} />
                  <Route path="/analytics" element={<StudentAnalytics />} />
                  <Route path="/insights" element={<InterventionInsights />} />
                  <Route path="/assess/individual" element={<IndividualAssessment />} />
                  <Route path="/assess/batch" element={<BatchAssessment />} />
                  <Route path="/model/performance" element={<ModelPerformance />} />
                  <Route path="/model/explainability" element={<ExplainableAI />} />
                  <Route path="/model/fairness" element={<FairnessAnalysis />} />
                  <Route path="/docs" element={<ReportsDocs />} />
                  <Route path="*" element={<NotFound />} />
                </Route>
              </Routes>
            </Suspense>
          </BrowserRouter>
          <Toaster position="top-right" />
        </TooltipProvider>
      </ScenarioProvider>
    </ThemeProvider>
  )
}
