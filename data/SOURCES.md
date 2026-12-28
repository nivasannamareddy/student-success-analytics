# Dataset Sources and Attribution

## Primary Dataset

**Name:** Student Performance Data Set
**Source:** UCI Machine Learning Repository
**URL:** https://archive.ics.uci.edu/dataset/320/student+performance
**Files used:** `student-mat.csv` (Mathematics course, 395 students), `student-por.csv` (Portuguese language course, 649 students)

## Citation

> P. Cortez and A. Silva. Using Data Mining to Predict Secondary School Student
> Performance. In A. Brito and J. Teixeira Eds., Proceedings of 5th FUture
> BUsiness TEChnology Conference (FUBUTEC 2008) pp. 5-12, Porto, Portugal,
> April 2008, EUROSIS, ISBN 978-9077381-39-7.

## License

This dataset is made available by the UCI Machine Learning Repository under the
**Creative Commons Attribution 4.0 International (CC BY 4.0)** license. Reuse,
redistribution, and adaptation are permitted provided appropriate credit is
given to the original authors (Paulo Cortez, University of Minho, and Alice
Silva). This project retains that attribution throughout its documentation.

## Important Context and Limitations

- The data was collected from two secondary schools (Gabriel Pereira and
  Mousinho da Silveira) in Portugal during the 2005-2006 school year.
- The dataset does not directly record dropout events, enrollment status
  changes, or confirmed disengagement. It records academic, demographic, and
  social attributes alongside three period grades (G1, G2, G3) on a 0-20
  scale.
- The original dataset documentation (`data/raw/student.txt`) and the
  authors' own R merge script (`data/raw/student-merge.R`) report 382
  overlapping rows, found by inner-joining the two files on 13 shared
  demographic/family attributes. That 382 figure counts **merged row pairs**,
  not unique students: because the 13-attribute key is not a true student ID,
  a small number of students share an identical attribute combination by
  coincidence, so a plain join produces more rows than there are actual
  overlapping students. This project's own grouping (same 13 keys, see
  `src/preprocessing.py`) instead collapses each distinct attribute
  combination into one group regardless of how many rows share it, yielding
  **369 unique overlapping student groups** (360 ordinary 1-math/1-Portuguese
  pairs, plus 9 groups of 3-4 rows where multiple students coincidentally
  share identical attributes). This grouping, not the raw 382 count, is what
  is used to prevent train/test leakage, since it only requires that no
  group's rows be split across the boundary — it does not need the key to be
  a perfect per-student identifier.
- The population (Portuguese secondary students, 2005-2006) differs from any
  current U.S. student population in grading scale, curriculum, culture, and
  time period. Findings from this dataset are illustrative of a modeling
  approach, not a validated predictor for any specific organization's
  students. See `docs/MODEL_CARD.md` and `docs/DATA_CARD.md` for the full
  discussion of applicability limits.
