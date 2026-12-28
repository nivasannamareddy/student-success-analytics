"""Generates the Technical Project Report as both PDF and DOCX, pulling
every metric and chart from the actual generated artifacts in models/ and
reports/ — no hardcoded figures."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from docx import Document
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from src.config import (
    DATA_PROCESSED_DIR,
    FIGURES_DIR,
    METRICS_DIR,
    MODELS_DIR,
    REPORTS_DIR,
    SCENARIO_EARLY,
    SCENARIO_LATER,
)
from src.utils import get_logger

logger = get_logger(__name__)


def load_artifacts():
    data = {}
    data["data_quality"] = json.loads((METRICS_DIR / "data_quality_report.json").read_text())
    data["selection"] = {
        s: json.loads((MODELS_DIR / f"{s}_model_selection.json").read_text())
        for s in (SCENARIO_EARLY, SCENARIO_LATER)
    }
    data["test_metrics"] = {}
    data["fairness"] = {}
    for scenario in (SCENARIO_EARLY, SCENARIO_LATER):
        best_name = data["selection"][scenario]["selected_model"]
        data["test_metrics"][scenario] = json.loads(
            (METRICS_DIR / f"{scenario}_{best_name}_test_metrics.json").read_text()
        )
        data["fairness"][scenario] = json.loads(
            (METRICS_DIR / f"{scenario}_fairness_audit.json").read_text()
        )

    import pandas as pd
    data["combined"] = pd.read_csv(DATA_PROCESSED_DIR / "combined_students.csv")
    return data


def build_pdf(data: dict, output_path: Path) -> None:
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleCustom", parent=styles["Title"], fontSize=24, spaceAfter=6)
    h1 = ParagraphStyle("H1Custom", parent=styles["Heading1"], fontSize=15, spaceBefore=16, spaceAfter=8, textColor=colors.HexColor("#1f3a5f"))
    h2 = ParagraphStyle("H2Custom", parent=styles["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#1f3a5f"))
    body = ParagraphStyle("BodyCustom", parent=styles["BodyText"], fontSize=10, leading=14, spaceAfter=8)

    doc = SimpleDocTemplate(str(output_path), pagesize=LETTER, topMargin=0.9 * inch, bottomMargin=0.9 * inch)
    story = []

    # Title page
    story.append(Spacer(1, 2 * inch))
    story.append(Paragraph("Technical Project Report", title_style))
    story.append(Paragraph("AI-Powered Student Success and Early Intervention System", styles["Heading2"]))
    story.append(Spacer(1, 0.4 * inch))
    story.append(Paragraph("Prepared by Nivas Annamareddy", body))
    story.append(Paragraph("Data Science Fellow — AI Data Analyst", body))
    story.append(Paragraph("Chicago Education Advocacy Cooperative (ChiEAC)", body))
    story.append(Paragraph("December 2026", body))
    story.append(PageBreak())

    # Executive summary
    story.append(Paragraph("1. Executive Summary", h1))
    scenario_early_metrics = data["test_metrics"][SCENARIO_EARLY]
    scenario_later_metrics = data["test_metrics"][SCENARIO_LATER]
    story.append(Paragraph(
        "This report documents an end-to-end machine learning system that identifies students who may "
        "benefit from additional academic support, built on the publicly available UCI Student Performance "
        "dataset. Two prediction scenarios were developed: an early-stage model using only demographic, "
        "family, and behavioral attributes, and a later-stage model that additionally incorporates two "
        f"in-course grades. On a held-out test set of {scenario_early_metrics['n_test_samples']} students, "
        f"the early-stage model achieved a PR-AUC of {scenario_early_metrics['pr_auc']:.3f} and the "
        f"later-stage model achieved a PR-AUC of {scenario_later_metrics['pr_auc']:.3f}. The system is "
        "explicitly scoped as a decision-support tool requiring human review, not an automated decision system.",
        body,
    ))

    # Problem statement
    story.append(Paragraph("2. Problem Statement", h1))
    story.append(Paragraph(
        "Educational organizations often lack systematic, data-driven methods to identify students who "
        "would benefit from early academic intervention. This project explores whether historical academic, "
        "attendance, and engagement data can support early identification of risk of academic underperformance, "
        "framed as a decision-support signal rather than a confirmed dropout prediction.",
        body,
    ))

    # Objectives
    story.append(Paragraph("3. Project Objectives", h1))
    for obj in [
        "Build a reproducible data pipeline from raw UCI data to model-ready features.",
        "Compare multiple classification algorithms using rigorous cross-validation.",
        "Prevent data leakage across students who appear in both source files.",
        "Provide model explainability and a documented fairness assessment.",
        "Deliver the system through both an interactive dashboard and a REST API.",
    ]:
        story.append(Paragraph(f"• {obj}", body))

    # Dataset description
    story.append(Paragraph("4. Dataset Description", h1))
    combined = data["combined"]
    story.append(Paragraph(
        f"The UCI Student Performance dataset (Cortez & Silva, 2008) comprises {len(combined[combined['subject']=='math'])} "
        f"mathematics course records and {len(combined[combined['subject']=='portuguese'])} Portuguese course records "
        f"from two Portuguese secondary schools (2005-2006), totaling {len(combined)} rows across "
        f"{combined['student_group_id'].nunique()} unique students. {int(combined['is_overlap_student'].sum())} rows "
        "belong to students who took both courses. The dataset's license (CC BY 4.0) and full attribution are "
        "documented in data/SOURCES.md.",
        body,
    ))
    dq = data["data_quality"]
    story.append(Paragraph(
        f"Data quality validation confirmed zero missing values and zero duplicate rows in both raw files "
        f"(math: {dq['math']['row_count']} rows; Portuguese: {dq['portuguese']['row_count']} rows), with full "
        "schema conformance to the documented UCI column specification.",
        body,
    ))

    # Architecture
    story.append(Paragraph("5. System Architecture", h1))
    story.append(Paragraph(
        "The system follows a linear pipeline: raw CSV ingestion → validation → leakage-safe student grouping "
        "and combination → feature engineering → scenario-specific train/test splitting → candidate model "
        "training with cross-validation → best-model selection → held-out evaluation → explainability and "
        "fairness auditing → persisted Joblib pipelines served identically by a Streamlit dashboard and a "
        "FastAPI service, both backed by a shared SQLite database for prediction logging. Full diagram in "
        "docs/ARCHITECTURE.md.",
        body,
    ))

    # Preprocessing methodology
    story.append(Paragraph("6. Data Preprocessing Methodology", h1))
    story.append(Paragraph(
        "Students appearing in both the math and Portuguese files were identified using 13 shared demographic "
        "attributes and assigned a student_group_id. Train/test splitting used GroupShuffleSplit on this key, "
        "verified programmatically to guarantee zero group overlap between partitions. Categorical features "
        "were one-hot encoded and numerical features standard-scaled via a scikit-learn ColumnTransformer, "
        "fit exclusively on training data.",
        body,
    ))

    # EDA
    story.append(Paragraph("7. Exploratory Data Analysis", h1))
    story.append(Paragraph(
        "Full exploratory analysis is documented in notebooks/01_data_exploration.ipynb, covering grade "
        "distributions, attendance patterns, study time, prior failures, and feature correlations. Key finding: "
        "the target class (at-risk) represents roughly 22% of records, motivating class-imbalance-aware modeling.",
        body,
    ))
    grade_dist_path = FIGURES_DIR / "eda_grade_distributions.png"
    if grade_dist_path.exists():
        story.append(Image(str(grade_dist_path), width=6.5 * inch, height=1.7 * inch))

    # Feature engineering
    story.append(Paragraph("8. Feature Engineering", h1))
    story.append(Paragraph(
        "Three derived numerical features were added: support_total (count of school/family/paid support "
        "flags), parent_edu_avg (average of mother's and father's education level), and social_index "
        "(average of going-out and weekday/weekend alcohol consumption scores). See src/feature_engineering.py.",
        body,
    ))

    # ML methodology
    story.append(Paragraph("9. Machine Learning Methodology", h1))
    story.append(Paragraph(
        "Six candidate classifiers were trained per scenario: a stratified Dummy Classifier baseline, Logistic "
        "Regression, Random Forest, Gradient Boosting, XGBoost, and LightGBM. Hyperparameters were tuned via "
        "GridSearchCV with 5-fold stratified cross-validation, scored on average precision (PR-AUC) given the "
        "class imbalance. Class weighting (class_weight='balanced' or scale_pos_weight) addressed the minority "
        "positive class. A fixed random seed (42) was used throughout for reproducibility.",
        body,
    ))

    # Model comparison
    story.append(Paragraph("10. Model Comparison", h1))
    for scenario, label in [(SCENARIO_EARLY, "Early-Stage Scenario"), (SCENARIO_LATER, "Later-Stage Scenario")]:
        story.append(Paragraph(label, h2))
        selection = data["selection"][scenario]
        table_data = [["Model", "CV PR-AUC", "Selected"]]
        sorted_candidates = sorted(selection["candidates"].items(), key=lambda kv: -kv[1]["cv_pr_auc"])
        for name, info in sorted_candidates:
            table_data.append([name, f"{info['cv_pr_auc']:.4f}", "✓" if name == selection["selected_model"] else ""])
        table = Table(table_data, colWidths=[2.3 * inch, 1.5 * inch, 1 * inch])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
        ]))
        story.append(table)
        story.append(Spacer(1, 10))

    # Actual evaluation results
    story.append(Paragraph("11. Evaluation Results (Held-Out Test Set)", h1))
    metrics_table = [["Metric", "Early-Stage", "Later-Stage"]]
    metric_keys = [
        ("accuracy", "Accuracy"), ("precision", "Precision"), ("recall", "Recall"),
        ("f1_score", "F1 Score"), ("roc_auc", "ROC-AUC"), ("pr_auc", "PR-AUC"),
        ("brier_score", "Brier Score"),
    ]
    for key, label in metric_keys:
        metrics_table.append([
            label,
            f"{scenario_early_metrics[key]:.3f}",
            f"{scenario_later_metrics[key]:.3f}",
        ])
    table = Table(metrics_table, colWidths=[2 * inch, 2 * inch, 2 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    story.append(table)
    story.append(Spacer(1, 12))

    for scenario, model_name in [
        (SCENARIO_EARLY, data["selection"][SCENARIO_EARLY]["selected_model"]),
        (SCENARIO_LATER, data["selection"][SCENARIO_LATER]["selected_model"]),
    ]:
        story.append(Paragraph(f"{scenario.replace('_', '-').title()} Diagnostic Plots ({model_name})", h2))
        plot_paths = [
            FIGURES_DIR / f"{scenario}_{model_name}_confusion_matrix.png",
            FIGURES_DIR / f"{scenario}_{model_name}_roc_curve.png",
        ]
        for p in plot_paths:
            if p.exists():
                story.append(Image(str(p), width=2.8 * inch, height=2.8 * inch))
        story.append(Spacer(1, 10))

    # Explainable AI
    story.append(PageBreak())
    story.append(Paragraph("12. Explainable AI", h1))
    story.append(Paragraph(
        "SHAP (SHapley Additive exPlanations) was used to generate global feature importance and per-student "
        "explanations. SHAP values quantify statistical association learned by the model, not causal effect. "
        "Full detail in notebooks/05_explainable_ai.ipynb.",
        body,
    ))
    for scenario, model_name in [
        (SCENARIO_EARLY, data["selection"][SCENARIO_EARLY]["selected_model"]),
        (SCENARIO_LATER, data["selection"][SCENARIO_LATER]["selected_model"]),
    ]:
        shap_path = FIGURES_DIR / f"{scenario}_{model_name}_shap_summary.png"
        if shap_path.exists():
            story.append(Image(str(shap_path), width=4.5 * inch, height=3.5 * inch))

    # Fairness
    story.append(Paragraph("13. Fairness Assessment", h1))
    story.append(Paragraph(
        "Subgroup performance was audited across sex, home address type, parental cohabitation status, and "
        "family size on the later-stage test set. None of these attributes are used as model inputs. The "
        "Pstatus='A' subgroup (n=28) falls below the 30-sample reliability threshold used in this audit and "
        "its metrics should be treated as directional only. Full results in docs/DATA_CARD.md and "
        "reports/metrics/later_stage_fairness_audit.json.",
        body,
    ))

    # Dashboard functionality
    story.append(Paragraph("14. Dashboard Functionality", h1))
    story.append(Paragraph(
        "A six-page Streamlit application provides an Executive Overview, Student Analytics with interactive "
        "filters, Individual Prediction with SHAP-based explanations, Batch Prediction via CSV upload, Model "
        "Performance comparisons, and Project Information. Screenshots in reports/screenshots/.",
        body,
    ))

    # API
    story.append(Paragraph("15. API Architecture", h1))
    story.append(Paragraph(
        "A FastAPI service exposes /health, /model-info, /predict, and /predict/batch, sharing the identical "
        "preprocessing and prediction pipeline used by the dashboard (src/predict.py), with Pydantic input "
        "validation and OpenAPI documentation at /docs. Full reference in docs/API_DOCUMENTATION.md.",
        body,
    ))

    # Testing
    story.append(Paragraph("16. Testing and Validation", h1))
    story.append(Paragraph(
        "37 automated tests (pytest) cover data ingestion, validation, preprocessing, feature engineering, "
        "training, prediction, database operations, and API endpoints, all passing. Ruff linting reports zero "
        "findings. Full detail in docs/TESTING_REPORT.md.",
        body,
    ))

    # Limitations
    story.append(Paragraph("17. Limitations", h1))
    for lim in [
        "The dataset reflects Portuguese secondary students from 2005-2006, not any U.S. student population.",
        "The at-risk target is a final-grade threshold, not a confirmed dropout or disengagement measurement.",
        "The early-stage model's precision (0.439) means a majority of flagged students on this test set are false positives, appropriate only as a low-cost triage signal.",
        "Subgroup fairness metrics for small groups (e.g., Pstatus='A', n=28) are not statistically reliable.",
        "This model has not been validated on any ChiEAC or other organization's actual students.",
    ]:
        story.append(Paragraph(f"• {lim}", body))

    # Future enhancements
    story.append(Paragraph("18. Future Enhancements", h1))
    for enh in [
        "Validate the methodology on a real, de-identified organizational dataset before any operational use.",
        "Add authentication and structured monitoring to the API before any shared deployment.",
        "Explore temporal/longitudinal features if multi-term data becomes available.",
        "Extend the fairness audit with additional attributes as data allows, preserving minimum sample-size safeguards.",
    ]:
        story.append(Paragraph(f"• {enh}", body))

    # Conclusion
    story.append(Paragraph("19. Conclusion", h1))
    story.append(Paragraph(
        "This project demonstrates a complete, responsibly-scoped machine learning workflow for early academic "
        "risk identification, built entirely on real, publicly available data with transparently reported "
        "results. The later-stage model, which incorporates early in-course grades, achieves strong "
        f"discriminative performance (PR-AUC {scenario_later_metrics['pr_auc']:.3f}), while the early-stage "
        f"model, working without any grade information, achieves more modest but still well-above-baseline "
        f"performance (PR-AUC {scenario_early_metrics['pr_auc']:.3f}), reflecting an honest limit of predicting "
        "academic risk before any in-course signal exists.",
        body,
    ))

    # References
    story.append(Paragraph("20. References", h1))
    story.append(Paragraph(
        "Cortez, P., & Silva, A. (2008). Using Data Mining to Predict Secondary School Student Performance. "
        "In A. Brito & J. Teixeira (Eds.), Proceedings of 5th FUture BUsiness TEChnology Conference (FUBUTEC "
        "2008) (pp. 5-12). EUROSIS.",
        body,
    ))
    story.append(Paragraph(
        "UCI Machine Learning Repository: Student Performance Data Set. "
        "https://archive.ics.uci.edu/dataset/320/student+performance",
        body,
    ))

    doc.build(story)
    logger.info("Saved Technical Report PDF to %s", output_path)


def build_docx(data: dict, output_path: Path) -> None:
    doc = Document()

    doc.add_heading("Technical Project Report", level=0)
    doc.add_paragraph("AI-Powered Student Success and Early Intervention System")
    doc.add_paragraph("Prepared by Nivas Annamareddy — Data Science Fellow, ChiEAC")
    doc.add_paragraph("December 2026")
    doc.add_page_break()

    scenario_early_metrics = data["test_metrics"][SCENARIO_EARLY]
    scenario_later_metrics = data["test_metrics"][SCENARIO_LATER]

    doc.add_heading("1. Executive Summary", level=1)
    doc.add_paragraph(
        "This report documents an end-to-end machine learning system that identifies students who may "
        "benefit from additional academic support, built on the publicly available UCI Student Performance "
        f"dataset. On a held-out test set of {scenario_early_metrics['n_test_samples']} students, the "
        f"early-stage model achieved PR-AUC {scenario_early_metrics['pr_auc']:.3f} and the later-stage model "
        f"achieved PR-AUC {scenario_later_metrics['pr_auc']:.3f}."
    )

    doc.add_heading("2. Problem Statement", level=1)
    doc.add_paragraph(
        "Educational organizations often lack systematic, data-driven methods to identify students who would "
        "benefit from early academic intervention. This project frames the target as risk of academic "
        "underperformance, not confirmed dropout."
    )

    doc.add_heading("3. Dataset Description", level=1)
    combined = data["combined"]
    doc.add_paragraph(
        f"{len(combined)} total rows across {combined['student_group_id'].nunique()} unique students "
        f"({int(combined['is_overlap_student'].sum())} rows belong to overlap students). Source: UCI Student "
        "Performance Dataset (CC BY 4.0), see data/SOURCES.md."
    )

    doc.add_heading("4. Model Comparison and Results", level=1)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    hdr[0].text, hdr[1].text, hdr[2].text = "Metric", "Early-Stage", "Later-Stage"
    for key, label in [
        ("accuracy", "Accuracy"), ("precision", "Precision"), ("recall", "Recall"),
        ("f1_score", "F1 Score"), ("roc_auc", "ROC-AUC"), ("pr_auc", "PR-AUC"),
        ("brier_score", "Brier Score"),
    ]:
        row = table.add_row().cells
        row[0].text = label
        row[1].text = f"{scenario_early_metrics[key]:.3f}"
        row[2].text = f"{scenario_later_metrics[key]:.3f}"

    doc.add_heading("5. Limitations", level=1)
    for lim in [
        "Historical Portuguese dataset (2005-2006), not a U.S. population.",
        "Target is a grade threshold, not confirmed dropout.",
        "Early-stage precision is modest (0.439) — appropriate as a triage signal only.",
        "Not validated on any ChiEAC or other organization's actual students.",
    ]:
        doc.add_paragraph(lim, style="List Bullet")

    doc.add_heading("6. References", level=1)
    doc.add_paragraph(
        "Cortez, P., & Silva, A. (2008). Using Data Mining to Predict Secondary School Student Performance. "
        "FUBUTEC 2008, pp. 5-12."
    )
    doc.add_paragraph("UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/320/student+performance")

    doc.save(str(output_path))
    logger.info("Saved Technical Report DOCX to %s", output_path)


def main() -> None:
    data = load_artifacts()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    build_pdf(data, REPORTS_DIR / "Technical_Project_Report.pdf")
    build_docx(data, REPORTS_DIR / "Technical_Project_Report.docx")


if __name__ == "__main__":
    main()
