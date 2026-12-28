"""Batch Prediction — upload a CSV of students for bulk scoring."""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_SAMPLES_DIR, MODELS_DIR, SCENARIO_EARLY, SCENARIO_LATER
from src.database import init_database, log_prediction
from src.predict import predict_batch

st.set_page_config(page_title="Batch Prediction", page_icon="📁", layout="wide")
init_database()

st.title("Batch Prediction")
st.caption("Upload a CSV of students to generate risk estimates for the whole group.")

scenario_choice = st.radio(
    "Prediction scenario",
    options=[SCENARIO_EARLY, SCENARIO_LATER],
    format_func=lambda s: "Early-stage (no grades)" if s == SCENARIO_EARLY else "Later-stage (G1 + G2)",
    horizontal=True,
)

sample_path = DATA_SAMPLES_DIR / f"{scenario_choice}_batch_template.csv"
if sample_path.exists():
    with open(sample_path, "rb") as f:
        st.download_button(
            "Download sample CSV template", data=f, file_name=sample_path.name, mime="text/csv",
        )

model_path = MODELS_DIR / f"{scenario_choice}_best_model.joblib"
if not model_path.exists():
    st.error(f"No trained model found for the '{scenario_choice}' scenario. Run `make train` first.")
    st.stop()

uploaded_file = st.file_uploader("Upload student CSV", type="csv")

if uploaded_file is not None:
    try:
        input_df = pd.read_csv(uploaded_file)
    except Exception as exc:
        st.error(f"Could not read the uploaded file: {exc}")
        st.stop()

    from src.preprocessing import get_raw_input_columns
    required_columns = get_raw_input_columns(scenario_choice)
    missing_columns = [c for c in required_columns if c not in input_df.columns]

    if missing_columns:
        st.error(f"Uploaded file is missing required columns: {missing_columns}")
        st.stop()

    row_errors = []
    for idx, row in input_df.iterrows():
        if row.isna().any():
            row_errors.append(f"Row {idx}: contains missing values")

    if row_errors:
        with st.expander(f"⚠️ {len(row_errors)} row(s) have validation warnings"):
            for err in row_errors[:50]:
                st.write(err)

    try:
        result_df = predict_batch(scenario_choice, input_df.dropna(subset=required_columns))
    except Exception as exc:
        st.error(f"Batch prediction failed: {exc}")
        st.stop()

    for _, row in result_df.iterrows():
        log_prediction(
            scenario=scenario_choice, model_version="v1.0.0",
            probability_at_risk=float(row["probability_at_risk"]),
            predicted_at_risk=int(row["predicted_at_risk"]),
            support_priority=row["support_priority"], source="dashboard_batch",
        )

    st.markdown("---")
    st.subheader("Batch Prediction Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Records Scored", f"{len(result_df):,}")
    col2.metric("Flagged At-Risk", f"{int(result_df['predicted_at_risk'].sum()):,}")
    col3.metric("Average Risk Probability", f"{result_df['probability_at_risk'].mean() * 100:.1f}%")

    st.subheader("Prediction Results")
    st.dataframe(result_df, use_container_width=True)

    csv_bytes = result_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download prediction results as CSV", data=csv_bytes,
        file_name=f"{scenario_choice}_batch_predictions.csv", mime="text/csv",
    )
