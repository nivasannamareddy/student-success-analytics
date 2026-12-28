# Data Dictionary — UCI Student Performance Dataset

Source columns as documented by the UCI Machine Learning Repository
(`student-mat.csv`, `student-por.csv`). Both files share an identical schema
of 33 columns. The original attribute documentation shipped by the dataset
authors is preserved verbatim at `data/raw/student.txt`; their official R
overlap-merge script is preserved at `data/raw/student-merge.R`. This table
restates the same information for convenience and cross-references the
engineered columns this project adds.

| Column | Type | Description | Values |
|---|---|---|---|
| school | categorical | Student's school | "GP" (Gabriel Pereira), "MS" (Mousinho da Silveira) |
| sex | categorical | Student's sex | "F", "M" |
| age | numeric | Student's age | 15-22 |
| address | categorical | Home address type | "U" (urban), "R" (rural) |
| famsize | categorical | Family size | "LE3" (<=3), "GT3" (>3) |
| Pstatus | categorical | Parent's cohabitation status | "T" (living together), "A" (apart) |
| Medu | numeric | Mother's education | 0 (none) to 4 (higher education) |
| Fedu | numeric | Father's education | 0 (none) to 4 (higher education) |
| Mjob | categorical | Mother's job | "teacher", "health", "services", "at_home", "other" |
| Fjob | categorical | Father's job | "teacher", "health", "services", "at_home", "other" |
| reason | categorical | Reason to choose this school | "home", "reputation", "course", "other" |
| guardian | categorical | Student's guardian | "mother", "father", "other" |
| traveltime | numeric | Home to school travel time | 1 (<15 min) to 4 (>1 hour) |
| studytime | numeric | Weekly study time | 1 (<2 hours) to 4 (>10 hours) |
| failures | numeric | Number of past class failures | 0 to 4 (capped at 4 in the source data) |
| schoolsup | categorical | Extra educational support | "yes", "no" |
| famsup | categorical | Family educational support | "yes", "no" |
| paid | categorical | Extra paid classes (subject-specific) | "yes", "no" |
| activities | categorical | Extra-curricular activities | "yes", "no" |
| nursery | categorical | Attended nursery school | "yes", "no" |
| higher | categorical | Wants to pursue higher education | "yes", "no" |
| internet | categorical | Internet access at home | "yes", "no" |
| romantic | categorical | In a romantic relationship | "yes", "no" |
| famrel | numeric | Quality of family relationships | 1 (very bad) to 5 (excellent) |
| freetime | numeric | Free time after school | 1 (very low) to 5 (very high) |
| goout | numeric | Going out with friends | 1 (very low) to 5 (very high) |
| Dalc | numeric | Workday alcohol consumption | 1 (very low) to 5 (very high) |
| Walc | numeric | Weekend alcohol consumption | 1 (very low) to 5 (very high) |
| health | numeric | Current health status | 1 (very bad) to 5 (very good) |
| absences | numeric | Number of school absences | 0 to 93 |
| G1 | numeric | First period grade | 0-20 |
| G2 | numeric | Second period grade | 0-20 |
| G3 | numeric | Final grade (target source) | 0-20 |

## Engineered / Derived Columns

| Column | Description |
|---|---|
| subject | "math" or "portuguese" — which source file the record came from |
| at_risk | Target label: 1 if G3 < 10 (fails the documented pass threshold on the 20-point scale), else 0 |
| support_total | Count of "yes" values across schoolsup, famsup, and paid |
| parent_edu_avg | Average of Medu and Fedu |
| social_index | Average of goout, Dalc, and Walc |
| is_overlap_student | 1 if the student record also appears in the other subject's file |

## Prediction Scenarios

| Scenario | Input features | Excluded |
|---|---|---|
| Early-stage | All columns above except G1, G2, G3 | G1, G2, G3 |
| Later-stage | All columns above except G3, plus G1 and G2 | G3 |

The target `at_risk` is always derived from `G3` and is never used as an
input feature in either scenario.
