import {
  LayoutDashboard,
  LineChart,
  UserSearch,
  FileSpreadsheet,
  Lightbulb,
  Gauge,
  BrainCircuit,
  Scale,
  BookOpen,
  type LucideIcon,
} from "lucide-react"

export interface NavItem {
  label: string
  shortLabel?: string
  to: string
  icon: LucideIcon
  keywords?: string
}

export interface NavGroup {
  label: string
  items: NavItem[]
}

export const navGroups: NavGroup[] = [
  {
    label: "Overview",
    items: [{ label: "Executive Overview", shortLabel: "Overview", to: "/", icon: LayoutDashboard, keywords: "home dashboard summary" }],
  },
  {
    label: "Analyze",
    items: [
      { label: "Student Performance Analytics", shortLabel: "Student Analytics", to: "/analytics", icon: LineChart, keywords: "correlation distribution charts" },
      { label: "Intervention Insights", shortLabel: "Insights", to: "/insights", icon: Lightbulb, keywords: "findings recommendations" },
    ],
  },
  {
    label: "Assess",
    items: [
      { label: "Individual Student Assessment", shortLabel: "Individual", to: "/assess/individual", icon: UserSearch, keywords: "single prediction risk" },
      { label: "Batch Assessment", shortLabel: "Batch", to: "/assess/batch", icon: FileSpreadsheet, keywords: "csv upload bulk" },
    ],
  },
  {
    label: "Model",
    items: [
      { label: "Model Performance", to: "/model/performance", icon: Gauge, keywords: "accuracy precision recall roc" },
      { label: "Explainable AI", to: "/model/explainability", icon: BrainCircuit, keywords: "shap feature importance" },
      { label: "Fairness Analysis", to: "/model/fairness", icon: Scale, keywords: "bias subgroup audit" },
    ],
  },
  {
    label: "Resources",
    items: [{ label: "Reports & Documentation", to: "/docs", icon: BookOpen, keywords: "readme model card data card" }],
  },
]

export const allNavItems: NavItem[] = navGroups.flatMap((g) => g.items)
