"""Individual Student Prediction — single-student risk estimate with
explanations and suggested (human-reviewed) support options."""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_PROCESSED_DIR, MODELS_DIR, SCENARIO_EARLY, SCENARIO_LATER
from src.database import init_database, log_prediction
from src.predict import predict_single
from src.utils import get_logger

st.set_page_config(page_title="Individual Prediction", page_icon="🧑‍🎓", layout="wide")
logger = get_logger(__name__)
init_database()

st.title("Individual Student Prediction")
st.caption(
    "Enter supported student attributes to generate a decision-support risk "
    "estimate. All inputs are validated before scoring."
)

scenario_choice = st.radio(
    "Prediction scenario",
    options=[SCENARIO_EARLY, SCENARIO_LATER],
    format_func=lambda s: "Early-stage (no grades available yet)" if s == SCENARIO_EARLY else "Later-stage (G1 and G2 available)",
    horizontal=True,
)

model_path = MODELS_DIR / f"{scenario_choice}_best_model.joblib"
if not model_path.exists():
    st.error(f"No trained model found for the '{scenario_choice}' scenario. Run `make train` first.")
    st.stop()

with st.form("prediction_form"):
    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("Demographics")
        school = st.selectbox("School", ["GP", "MS"])
        sex = st.selectbox("Sex", ["F", "M"])
        age = st.number_input("Age", min_value=15, max_value=22, value=16)
        address = st.selectbox("Home address type", ["U", "R"], format_func=lambda x: "Urban" if x == "U" else "Rural")
        famsize = st.selectbox("Family size", ["LE3", "GT3"], format_func=lambda x: "3 or fewer" if x == "LE3" else "More than 3")
        pstatus = st.selectbox("Parents' cohabitation status", ["T", "A"], format_func=lambda x: "Living together" if x == "T" else "Living apart")
        subject = st.selectbox("Subject", ["math", "portuguese"])

    with col2:
        st.subheader("Family & Support")
        medu = st.slider("Mother's education level", 0, 4, 2)
        fedu = st.slider("Father's education level", 0, 4, 2)
        mjob = st.selectbox("Mother's job", ["teacher", "health", "services", "at_home", "other"])
        fjob = st.selectbox("Father's job", ["teacher", "health", "services", "at_home", "other"])
        reason = st.selectbox("Reason for choosing school", ["home", "reputation", "course", "other"])
        guardian = st.selectbox("Guardian", ["mother", "father", "other"])
        schoolsup = st.selectbox("Extra educational support", ["yes", "no"])
        famsup = st.selectbox("Family educational support", ["yes", "no"])
        paid = st.selectbox("Extra paid classes", ["yes", "no"])

    with col3:
        st.subheader("Behavior & Engagement")
        traveltime = st.slider("Travel time to school", 1, 4, 1)
        studytime = st.slider("Weekly study time", 1, 4, 2)
        failures = st.slider("Past class failures", 0, 4, 0)
        activities = st.selectbox("Extra-curricular activities", ["yes", "no"])
        nursery = st.selectbox("Attended nursery school", ["yes", "no"])
        higher = st.selectbox("Wants higher education", ["yes", "no"], index=0)
        internet = st.selectbox("Internet access at home", ["yes", "no"], index=0)
        romantic = st.selectbox("In a romantic relationship", ["yes", "no"])
        famrel = st.slider("Family relationship quality", 1, 5, 4)
        freetime = st.slider("Free time after school", 1, 5, 3)
        goout = st.slider("Going out with friends", 1, 5, 3)
        dalc = st.slider("Workday alcohol consumption", 1, 5, 1)
        walc = st.slider("Weekend alcohol consumption", 1, 5, 2)
        health = st.slider("Current health status", 1, 5, 4)
        absences = st.number_input("Number of absences", min_value=0, max_value=93, value=4)

    g1 = g2 = None
    if scenario_choice == SCENARIO_LATER:
        st.subheader("Early-period grades")
        gcol1, gcol2 = st.columns(2)
        g1 = gcol1.number_input("First period grade (G1)", min_value=0, max_value=20, value=12)
        g2 = gcol2.number_input("Second period grade (G2)", min_value=0, max_value=20, value=12)

    submitted = st.form_submit_button("Generate Prediction")

if submitted:
    input_row = {
        "school": school, "sex": sex, "age": age, "address": address, "famsize": famsize,
        "Pstatus": pstatus, "Medu": medu, "Fedu": fedu, "Mjob": mjob, "Fjob": fjob,
        "reason": reason, "guardian": guardian, "traveltime": traveltime, "studytime": studytime,
        "failures": failures, "schoolsup": schoolsup, "famsup": famsup, "paid": paid,
        "activities": activities, "nursery": nursery, "higher": higher, "internet": internet,
        "romantic": romantic, "famrel": famrel, "freetime": freetime, "goout": goout,
        "Dalc": dalc, "Walc": walc, "health": health, "absences": absences, "subject": subject,
    }
    if scenario_choice == SCENARIO_LATER:
        input_row["G1"] = g1
        input_row["G2"] = g2

    try:
        result = predict_single(scenario_choice, input_row)
    except Exception as exc:
        st.error(f"Prediction failed: {exc}")
        st.stop()

    log_prediction(
        scenario=result["scenario"], model_version="v1.0.0",
        probability_at_risk=result["probability_at_risk"],
        predicted_at_risk=result["predicted_at_risk"],
        support_priority=result["support_priority"], source="dashboard",
    )

    st.markdown("---")
    st.subheader("Prediction Result")

    rcol1, rcol2, rcol3 = st.columns(3)
    rcol1.metric("Probability of Academic Underperformance", f"{result['probability_at_risk'] * 100:.1f}%")
    rcol2.metric("Support Priority", result["support_priority"])
    rcol3.metric("Prediction", "At Risk" if result["predicted_at_risk"] else "Not At Risk")

    st.subheader("Suggested Support Options")
    st.caption("These are informational suggestions for staff consideration, not automated decisions.")
    for option in result["suggested_support_options"]:
        st.write(f"- {option}")

    with st.expander("Contributing factors (model explanation)"):
        try:
            import joblib

            from src.explainability import explain_single_prediction

            pipeline = joblib.load(MODELS_DIR / f"{scenario_choice}_best_model.joblib")
            background_df = pd.read_csv(DATA_PROCESSED_DIR / f"{scenario_choice}_train.csv").sample(
                min(100, len(pd.read_csv(DATA_PROCESSED_DIR / f"{scenario_choice}_train.csv"))), random_state=42
            )
            row_df = pd.DataFrame([input_row])
            from src.feature_engineering import add_engineered_features
            row_df = add_engineered_features(row_df)
            contributions = explain_single_prediction(pipeline, row_df, scenario_choice, background_df)
            for c in contributions:
                st.write(f"- **{c['feature']}**: {c['direction']} (SHAP value {c['shap_value']:.3f})")
        except Exception as exc:
            st.info(f"Explanation unavailable: {exc}")

    st.markdown(
        '<div style="background-color:#fff8e6;border-left:4px solid #e6a817;padding:0.8rem;border-radius:4px;">'
        '<strong>Limitations:</strong> This estimate is derived from a historical dataset of Portuguese '
        'secondary students and reflects statistical associations, not causal or diagnostic conclusions. '
        'It should be treated as one input among many in a human-reviewed support decision.</div>',
        unsafe_allow_html=True,
    )
