import { BrowserRouter, Routes, Route } from "react-router-dom"
import { ThemeProvider } from "@/context/theme-context"
import { ScenarioProvider } from "@/context/scenario-context"
import { AppShell } from "@/components/shell/app-shell"
import { Toaster } from "@/components/ui/sonner"
import { TooltipProvider } from "@/components/ui/tooltip"

import ExecutiveOverview from "@/pages/executive-overview"
import StudentAnalytics from "@/pages/student-analytics"
import InterventionInsights from "@/pages/intervention-insights"
import IndividualAssessment from "@/pages/individual-assessment"
import BatchAssessment from "@/pages/batch-assessment"
import ModelPerformance from "@/pages/model-performance"
import ExplainableAI from "@/pages/explainable-ai"
import FairnessAnalysis from "@/pages/fairness-analysis"
import ReportsDocs from "@/pages/reports-docs"
import NotFound from "@/pages/not-found"

export default function App() {
  return (
    <ThemeProvider>
      <ScenarioProvider>
        <TooltipProvider delayDuration={150}>
          <BrowserRouter>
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
          </BrowserRouter>
          <Toaster position="top-right" />
        </TooltipProvider>
      </ScenarioProvider>
    </ThemeProvider>
  )
}
