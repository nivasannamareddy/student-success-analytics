import * as React from "react"
import type { Scenario } from "@/lib/api"

interface ScenarioContextValue {
  scenario: Scenario
  setScenario: (scenario: Scenario) => void
}

const ScenarioContext = React.createContext<ScenarioContextValue | null>(null)

export function ScenarioProvider({ children }: { children: React.ReactNode }) {
  const [scenario, setScenario] = React.useState<Scenario>("later_stage")
  const value = React.useMemo(() => ({ scenario, setScenario }), [scenario])
  return <ScenarioContext.Provider value={value}>{children}</ScenarioContext.Provider>
}

export function useScenario() {
  const ctx = React.useContext(ScenarioContext)
  if (!ctx) throw new Error("useScenario must be used within ScenarioProvider")
  return ctx
}
