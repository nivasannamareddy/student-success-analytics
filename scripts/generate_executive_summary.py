"""Generates a concise, nontechnical two-page Executive Summary PDF for an
executive director audience, using actual project results."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from src.config import (
    DATA_PROCESSED_DIR,
    METRICS_DIR,
    MODELS_DIR,
    REPORTS_DIR,
    SCENARIO_EARLY,
    SCENARIO_LATER,
)
from src.utils import get_logger

logger = get_logger(__name__)


def main() -> None:
    combined = pd.read_csv(DATA_PROCESSED_DIR / "combined_students.csv")
    selection = {
        s: json.loads((MODELS_DIR / f"{s}_model_selection.json").read_text())
        for s in (SCENARIO_EARLY, SCENARIO_LATER)
    }
    test_metrics = {
        s: json.loads((METRICS_DIR / f"{s}_{selection[s]['selected_model']}_test_metrics.json").read_text())
        for s in (SCENARIO_EARLY, SCENARIO_LATER)
    }

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title2", parent=styles["Title"], fontSize=20, textColor=colors.HexColor("#1f3a5f"))
    h1 = ParagraphStyle("H1x", parent=styles["Heading1"], fontSize=13, spaceBefore=14, spaceAfter=6, textColor=colors.HexColor("#1f3a5f"))
    body = ParagraphStyle("Bodyx", parent=styles["BodyText"], fontSize=10.5, leading=15, spaceAfter=8)

    doc = SimpleDocTemplate(
        str(REPORTS_DIR / "Executive_Summary.pdf"), pagesize=LETTER,
        topMargin=0.8 * inch, bottomMargin=0.8 * inch,
    )
    story = []

    story.append(Paragraph("Executive Summary", title_style))
    story.append(Paragraph("AI-Powered Student Success and Early Intervention System", styles["Heading3"]))
    story.append(Paragraph("Prepared for: ChiEAC Leadership  |  Prepared by: Nivas Annamareddy, Data Science Fellow", body))
    story.append(Spacer(1, 10))

    story.append(Paragraph("The Problem", h1))
    story.append(Paragraph(
        "Schools often identify struggling students only after performance has already declined, by which "
        "point intervention is harder and less effective. Earlier, data-informed signals could help staff "
        "offer support sooner — tutoring, attendance outreach, or advising — before a student falls further "
        "behind.",
        body,
    ))

    story.append(Paragraph("What We Built", h1))
    story.append(Paragraph(
        "A complete, working analytics system that uses a public academic dataset of over a thousand student "
        "records to demonstrate how historical attendance, study habits, family background, and (when "
        "available) early grades can flag students who may benefit from additional support. The system includes "
        "an interactive dashboard, a programmatic API, and full technical documentation — built to be reviewed, "
        "tested, and adapted, not treated as a finished product for any specific school population.",
        body,
    ))

    story.append(Paragraph("What We Found", h1))
    story.append(Paragraph(
        f"Using data from {combined['student_group_id'].nunique()} students, we tested two scenarios. When no "
        "grades are yet available, the system correctly flags about 7 in 10 of the students who go on to "
        "underperform, though a majority of its flags are false alarms — appropriate only as a low-cost early "
        "signal, not a final determination. Once two early-term grades become available, accuracy improves "
        "substantially: the system correctly identifies about 9 in 10 at-risk students with far fewer false "
        "alarms.",
        body,
    ))

    metrics_table = [["", "Before Any Grades", "After Early Grades"]]
    metrics_table.append([
        "Students correctly flagged as at-risk (recall)",
        f"{test_metrics[SCENARIO_EARLY]['recall']*100:.0f}%",
        f"{test_metrics[SCENARIO_LATER]['recall']*100:.0f}%",
    ])
    metrics_table.append([
        "Flagged students who were truly at-risk (precision)",
        f"{test_metrics[SCENARIO_EARLY]['precision']*100:.0f}%",
        f"{test_metrics[SCENARIO_LATER]['precision']*100:.0f}%",
    ])
    table = Table(metrics_table, colWidths=[3.2 * inch, 1.6 * inch, 1.6 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
    ]))
    story.append(table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Why This Matters for ChiEAC", h1))
    story.append(Paragraph(
        "This project demonstrates a responsible, transparent methodology for turning the data schools already "
        "collect into an early-warning signal for staff — with built-in safeguards: every prediction includes "
        "its own uncertainty and explanation, sensitive student characteristics are never used to drive "
        "predictions, and the tool is designed to inform a human's decision, never replace it.",
        body,
    ))

    story.append(Paragraph("Important Caveats", h1))
    story.append(Paragraph(
        "This system was built and tested on a public dataset of Portuguese secondary students from 2005-2006 "
        "— it has not been validated on ChiEAC's own students or any current U.S. school population. Before any "
        "real use, it would need to be retrained and revalidated on an organization's own (de-identified) data, "
        "with continued human oversight of every prediction.",
        body,
    ))

    story.append(Paragraph("Potential Benefits If Adapted and Validated", h1))
    for benefit in [
        "Earlier, more consistent identification of students who may need support.",
        "A transparent, explainable methodology staff can question and audit, rather than a black box.",
        "A foundation — data pipeline, model training, dashboard, and API — ready to be adapted to an organization's own records.",
    ]:
        story.append(Paragraph(f"• {benefit}", body))

    doc.build(story)
    logger.info("Saved Executive Summary PDF to %s", REPORTS_DIR / "Executive_Summary.pdf")


if __name__ == "__main__":
    main()
