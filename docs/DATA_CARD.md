# Data Card

## Dataset

**UCI Student Performance Dataset** (math: 395 rows, Portuguese: 649 rows,
1,044 rows combined, 662 unique students after accounting for 369
overlapping student groups found in both files). Source, license, and
citation are in `data/SOURCES.md`. Note: the dataset's own documentation
(`data/raw/student.txt`) and R merge script report 382 overlapping rows —
a row-pair count from a plain join on the 13-attribute key, not a count of
unique students. This project's grouping approach (used for leakage-safe
splitting) collapses the same key into 369 unique groups instead; see
`data/SOURCES.md` for the full explanation of this discrepancy.

## Collection Context

Collected via school reports and student questionnaires at two secondary
schools in Portugal (Gabriel Pereira, Mousinho da Silveira) during the
2005-2006 school year, as part of the original authors' research into data
mining for predicting student performance.

## Target Variable

`at_risk` = 1 if the final grade (G3) is below 10 on a 0-20 scale, else 0.
Base rate in the combined dataset: 22.0% (see Executive Overview dashboard
page); in the held-out test partitions used for evaluation: 23.9% (51/213)
for both scenarios, since the same leakage-safe split underlies both.

This label is a **grade threshold**, not a direct measurement of dropout,
disengagement, or any clinical/behavioral outcome. Any downstream framing
should preserve this distinction.

## Known Limitations

- **Population mismatch**: Portuguese secondary students, not any U.S.
  school population. Grading scales, curricula, and social context differ.
- **Age of data**: Collected in 2005-2006; educational and social patterns
  may have shifted substantially since.
- **Self-reported fields**: Alcohol consumption, family relationship
  quality, and free-time activities are self-reported via questionnaire and
  subject to recall and social-desirability bias.
- **Small subgroup sizes**: `Pstatus = "A"` (parents living apart) has only
  28 students in the later-stage test set — below the 30-sample reliability
  threshold used in this project's fairness audit.

## Subgroup Representation (Later-Stage Test Set, n=213)

| Attribute | Group | n | Reliable (n≥30) |
|---|---|---|---|
| sex | F | 130 | Yes |
| sex | M | 83 | Yes |
| address | U (urban) | 146 | Yes |
| address | R (rural) | 67 | Yes |
| Pstatus | T (together) | 185 | Yes |
| Pstatus | A (apart) | 28 | **No** |
| famsize | GT3 | 148 | Yes |
| famsize | LE3 | 65 | Yes |

Full per-group recall, F1, false-positive, and false-negative rates are in
`reports/metrics/{scenario}_fairness_audit.json` and the Model Performance
dashboard page. The `Pstatus = "A"` subgroup's metrics should be treated as
directional only, not a reliable fairness conclusion.

## Privacy

The raw dataset contains no names, student IDs, or other direct
identifiers. No additional identifying information is added anywhere in this
pipeline. The application's SQLite log stores only prediction metadata
(scenario, probability, timestamp) — never individual student attributes.

## Preprocessing Applied

See `src/preprocessing.py` and `src/feature_engineering.py`: student
grouping for leakage-safe splitting, one-hot encoding of categoricals,
standard scaling of numerics (fit on training data only), and three derived
features (`support_total`, `parent_edu_avg`, `social_index`).
