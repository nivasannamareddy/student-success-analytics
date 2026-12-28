"""Executive Overview — dataset-wide metrics computed dynamically from the
processed dataset and trained models."""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_PROCESSED_DIR, TARGET_COLUMN

st.set_page_config(page_title="Executive Overview", page_icon="📊", layout="wide")


@st.cache_data
def load_combined_data() -> pd.DataFrame:
    path = DATA_PROCESSED_DIR / "combined_students.csv"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


st.title("Executive Overview")
st.caption("All figures below are computed live from the processed dataset — nothing on this page is hardcoded.")

df = load_combined_data()

if df.empty:
    st.error("Processed dataset not found. Run `make data` (or `python src/preprocessing.py`) first.")
    st.stop()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Student Records", f"{len(df):,}")
col2.metric("Unique Students", f"{df['student_group_id'].nunique():,}")
col3.metric("Average Final Grade (G3)", f"{df['G3'].mean():.1f} / 20")
col4.metric("Students Flagged At-Risk", f"{df[TARGET_COLUMN].mean() * 100:.1f}%")

st.markdown("---")

left, right = st.columns(2)

with left:
    st.subheader("Final Grade Distribution")
    fig = px.histogram(df, x="G3", nbins=21, color="subject", barmode="overlay",
                        labels={"G3": "Final Grade (0-20)", "subject": "Subject"},
                        color_discrete_sequence=["#1f3a5f", "#e6a817"])
    fig.add_vline(x=10, line_dash="dash", line_color="red", annotation_text="Risk threshold (G3 < 10)")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Support-Priority Distribution")
    bins = pd.cut(df[TARGET_COLUMN], bins=[-0.1, 0.5, 1.1], labels=["Not At Risk", "At Risk"])
    priority_counts = bins.value_counts().reset_index()
    priority_counts.columns = ["Category", "Count"]
    fig = px.pie(priority_counts, names="Category", values="Count",
                 color="Category",
                 color_discrete_map={"Not At Risk": "#1f3a5f", "At Risk": "#c0392b"})
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

left2, right2 = st.columns(2)

with left2:
    st.subheader("Attendance (Absences) Trend by Final Grade")
    fig = px.scatter(df, x="absences", y="G3", color="subject",
                      labels={"absences": "Absences", "G3": "Final Grade"},
                      color_discrete_sequence=["#1f3a5f", "#e6a817"])
    st.plotly_chart(fig, use_container_width=True)

with right2:
    st.subheader("Study Time vs. At-Risk Rate")
    studytime_risk = df.groupby("studytime")[TARGET_COLUMN].mean().reset_index()
    studytime_risk.columns = ["Weekly Study Time Category (1=low, 4=high)", "At-Risk Rate"]
    fig = px.bar(studytime_risk, x="Weekly Study Time Category (1=low, 4=high)", y="At-Risk Rate",
                 color_discrete_sequence=["#1f3a5f"])
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.subheader("Key Analytical Insights")

insight_cols = st.columns(3)
failures_risk = df.groupby(df["failures"] > 0)[TARGET_COLUMN].mean()
insight_cols[0].info(
    f"Students with at least one prior class failure are flagged at-risk "
    f"{failures_risk.get(True, 0) * 100:.1f}% of the time, versus "
    f"{failures_risk.get(False, 0) * 100:.1f}% for students with no prior failures."
)

support_risk = df.groupby("schoolsup")[TARGET_COLUMN].mean()
insight_cols[1].info(
    f"At-risk rate is {support_risk.get('yes', 0) * 100:.1f}% among students already "
    f"receiving school educational support, versus {support_risk.get('no', 0) * 100:.1f}% "
    f"among those who are not."
)

overlap_rate = df["is_overlap_student"].mean()
insight_cols[2].info(
    f"{overlap_rate * 100:.1f}% of records belong to students who appear in both the "
    f"math and Portuguese datasets; these are grouped during train/test splitting to "
    f"prevent data leakage."
)
