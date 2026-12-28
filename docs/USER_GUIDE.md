# User Guide

## Who This Is For

School staff, advisors, and data analysts exploring whether early academic
indicators correlate with risk of underperformance, using this application
as a decision-support reference, not as an automated decision system.

## Getting Started

```bash
make setup      # create venv, install dependencies
make data       # download UCI dataset, build processed data
make train      # train and select the best model per scenario
make evaluate   # evaluate on held-out test data, generate SHAP plots
make dashboard  # launch the Streamlit app at http://localhost:8501
```

## Executive Overview

Dataset-wide metrics: record counts, grade distributions, at-risk rate, and
a few headline insights, all computed live from `data/processed/combined_students.csv`.

## Student Analytics

Use the sidebar filters (subject, sex, school, study time, age) to narrow
the population, then review grade distributions, attendance patterns, study
time trends, and a correlation matrix for the filtered group.

## Individual Prediction

1. Choose a scenario: **Early-stage** (no grades known yet) or **Later-stage**
   (G1 and G2 already recorded).
2. Fill in the student's attributes. All fields are required and validated
   against the dataset's documented ranges.
3. Click **Generate Prediction** to see the risk probability, support
   priority category, suggested support options, and the top SHAP
   contributing factors for that specific prediction.

Every prediction is logged (non-identifying fields only) to the local
SQLite database for audit purposes.

## Batch Prediction

1. Download the sample CSV template for your chosen scenario.
2. Fill in one row per student, keeping the column headers unchanged.
3. Upload the file. The app validates the schema before scoring and reports
   any row-level issues.
4. Download the results, which include a probability, binary prediction, and
   support-priority category per row.

## Model Performance

Compare all six candidate models' cross-validated PR-AUC, inspect the
selected model's held-out test metrics (accuracy, precision, recall,
ROC-AUC, PR-AUC, Brier score), view confusion matrix / ROC / PR / calibration
plots, SHAP global feature importance, and the subgroup fairness audit.

## Project Information

Objectives, dataset attribution, architecture diagram, methodology, and
responsible-AI notes.

## Important Reminders

- Predictions are statistical estimates from a historical, non-U.S. dataset.
  They are not validated on any specific organization's students.
- The target label reflects a final-grade threshold, not confirmed dropout.
- Every prediction should be reviewed by a human before any action is taken.
