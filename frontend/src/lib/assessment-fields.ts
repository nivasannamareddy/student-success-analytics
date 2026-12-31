export type FieldType = "select" | "number"

export interface FieldDef {
  name: string
  label: string
  type: FieldType
  section: string
  options?: { value: string; label: string }[]
  min?: number
  max?: number
  help?: string
}

export const assessmentSections = [
  "Demographics",
  "Family Background",
  "Academic History",
  "School Support",
  "Lifestyle & Engagement",
] as const

export const baseFields: FieldDef[] = [
  // Demographics
  { name: "school", label: "School", type: "select", section: "Demographics", options: [{ value: "GP", label: "Gabriel Pereira (GP)" }, { value: "MS", label: "Mousinho da Silveira (MS)" }] },
  { name: "sex", label: "Sex", type: "select", section: "Demographics", options: [{ value: "F", label: "Female" }, { value: "M", label: "Male" }] },
  { name: "age", label: "Age", type: "number", section: "Demographics", min: 15, max: 22 },
  { name: "address", label: "Address Type", type: "select", section: "Demographics", options: [{ value: "U", label: "Urban" }, { value: "R", label: "Rural" }] },
  { name: "famsize", label: "Family Size", type: "select", section: "Demographics", options: [{ value: "LE3", label: "≤ 3 members" }, { value: "GT3", label: "> 3 members" }] },
  { name: "Pstatus", label: "Parent Cohabitation", type: "select", section: "Demographics", options: [{ value: "T", label: "Living together" }, { value: "A", label: "Apart" }] },
  { name: "subject", label: "Subject", type: "select", section: "Demographics", options: [{ value: "math", label: "Math" }, { value: "portuguese", label: "Portuguese" }] },

  // Family Background
  { name: "Medu", label: "Mother's Education", type: "number", section: "Family Background", min: 0, max: 4, help: "0 = none, 4 = higher education" },
  { name: "Fedu", label: "Father's Education", type: "number", section: "Family Background", min: 0, max: 4, help: "0 = none, 4 = higher education" },
  { name: "Mjob", label: "Mother's Job", type: "select", section: "Family Background", options: ["teacher", "health", "services", "at_home", "other"].map((v) => ({ value: v, label: v })) },
  { name: "Fjob", label: "Father's Job", type: "select", section: "Family Background", options: ["teacher", "health", "services", "at_home", "other"].map((v) => ({ value: v, label: v })) },
  { name: "guardian", label: "Guardian", type: "select", section: "Family Background", options: [{ value: "mother", label: "Mother" }, { value: "father", label: "Father" }, { value: "other", label: "Other" }] },
  { name: "reason", label: "Reason for School Choice", type: "select", section: "Family Background", options: [{ value: "home", label: "Close to home" }, { value: "reputation", label: "Reputation" }, { value: "course", label: "Course preference" }, { value: "other", label: "Other" }] },

  // Academic History
  { name: "traveltime", label: "Travel Time to School", type: "number", section: "Academic History", min: 1, max: 4, help: "1 = <15min, 4 = >1hr" },
  { name: "studytime", label: "Weekly Study Time", type: "number", section: "Academic History", min: 1, max: 4, help: "1 = <2hrs, 4 = >10hrs" },
  { name: "failures", label: "Past Class Failures", type: "number", section: "Academic History", min: 0, max: 4 },
  { name: "absences", label: "School Absences", type: "number", section: "Academic History", min: 0, max: 93 },

  // School Support
  { name: "schoolsup", label: "Extra School Support", type: "select", section: "School Support", options: [{ value: "yes", label: "Yes" }, { value: "no", label: "No" }] },
  { name: "famsup", label: "Family Educational Support", type: "select", section: "School Support", options: [{ value: "yes", label: "Yes" }, { value: "no", label: "No" }] },
  { name: "paid", label: "Extra Paid Classes", type: "select", section: "School Support", options: [{ value: "yes", label: "Yes" }, { value: "no", label: "No" }] },
  { name: "activities", label: "Extracurricular Activities", type: "select", section: "School Support", options: [{ value: "yes", label: "Yes" }, { value: "no", label: "No" }] },
  { name: "nursery", label: "Attended Nursery School", type: "select", section: "School Support", options: [{ value: "yes", label: "Yes" }, { value: "no", label: "No" }] },
  { name: "higher", label: "Wants Higher Education", type: "select", section: "School Support", options: [{ value: "yes", label: "Yes" }, { value: "no", label: "No" }] },
  { name: "internet", label: "Internet Access at Home", type: "select", section: "School Support", options: [{ value: "yes", label: "Yes" }, { value: "no", label: "No" }] },
  { name: "romantic", label: "In a Romantic Relationship", type: "select", section: "School Support", options: [{ value: "yes", label: "Yes" }, { value: "no", label: "No" }] },

  // Lifestyle & Engagement
  { name: "famrel", label: "Family Relationship Quality", type: "number", section: "Lifestyle & Engagement", min: 1, max: 5 },
  { name: "freetime", label: "Free Time After School", type: "number", section: "Lifestyle & Engagement", min: 1, max: 5 },
  { name: "goout", label: "Going Out with Friends", type: "number", section: "Lifestyle & Engagement", min: 1, max: 5 },
  { name: "Dalc", label: "Workday Alcohol Use", type: "number", section: "Lifestyle & Engagement", min: 1, max: 5 },
  { name: "Walc", label: "Weekend Alcohol Use", type: "number", section: "Lifestyle & Engagement", min: 1, max: 5 },
  { name: "health", label: "Current Health Status", type: "number", section: "Lifestyle & Engagement", min: 1, max: 5 },
]

export const laterStageFields: FieldDef[] = [
  { name: "G1", label: "First Period Grade (G1)", type: "number", section: "Academic History", min: 0, max: 20 },
  { name: "G2", label: "Second Period Grade (G2)", type: "number", section: "Academic History", min: 0, max: 20 },
]

export const defaultValues: Record<string, string | number> = {
  school: "GP", sex: "F", age: 16, address: "U", famsize: "GT3", Pstatus: "T", subject: "math",
  Medu: 3, Fedu: 2, Mjob: "services", Fjob: "other", guardian: "mother", reason: "course",
  traveltime: 1, studytime: 2, failures: 0, absences: 4,
  schoolsup: "no", famsup: "yes", paid: "no", activities: "yes", nursery: "yes", higher: "yes",
  internet: "yes", romantic: "no",
  famrel: 4, freetime: 3, goout: 3, Dalc: 1, Walc: 2, health: 4,
  G1: 10, G2: 10,
}
