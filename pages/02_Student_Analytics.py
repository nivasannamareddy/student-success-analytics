"""Student Performance Analytics — interactive exploration with filters."""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_PROCESSED_DIR, TARGET_COLUMN

st.set_page_config(page_title="Student Analytics", page_icon="🔎", layout="wide")


@st.cache_data
def load_combined_data() -> pd.DataFrame:
    path = DATA_PROCESSED_DIR / "combined_students.csv"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


st.title("Student Performance Analytics")

df = load_combined_data()
if df.empty:
    st.error("Processed dataset not found. Run `make data` first.")
    st.stop()

st.sidebar.header("Filters")
subject_filter = st.sidebar.multiselect("Subject", options=sorted(df["subject"].unique()), default=list(df["subject"].unique()))
sex_filter = st.sidebar.multiselect("Sex", options=sorted(df["sex"].unique()), default=list(df["sex"].unique()))
school_filter = st.sidebar.multiselect("School", options=sorted(df["school"].unique()), default=list(df["school"].unique()))
studytime_range = st.sidebar.slider("Weekly Study Time Category", 1, 4, (1, 4))
age_range = st.sidebar.slider("Age", int(df["age"].min()), int(df["age"].max()), (int(df["age"].min()), int(df["age"].max())))

filtered = df[
    df["subject"].isin(subject_filter)
    & df["sex"].isin(sex_filter)
    & df["school"].isin(school_filter)
    & df["studytime"].between(*studytime_range)
    & df["age"].between(*age_range)
]

st.caption(f"Showing {len(filtered):,} of {len(df):,} records based on current filters.")

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs(["Grade Distributions", "Attendance", "Study Time", "Feature Relationships"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        fig = px.box(filtered, x="sex", y="G3", color="sex",
                     title="Final Grade by Sex", color_discrete_sequence=["#1f3a5f", "#e6a817"])
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.violin(filtered, x="school", y="G3", color="school", box=True,
                         title="Final Grade by School", color_discrete_sequence=["#1f3a5f", "#e6a817"])
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        fig = px.histogram(filtered, x="absences", nbins=30, title="Absence Distribution",
                            color_discrete_sequence=["#1f3a5f"])
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.scatter(filtered, x="absences", y="G3", color=TARGET_COLUMN,
                          title="Absences vs. Final Grade", labels={TARGET_COLUMN: "At Risk"},
                          color_continuous_scale=["#1f3a5f", "#c0392b"])
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    col1, col2 = st.columns(2)
    with col1:
        studytime_grade = filtered.groupby("studytime")["G3"].mean().reset_index()
        fig = px.bar(studytime_grade, x="studytime", y="G3", title="Average Final Grade by Study Time",
                     color_discrete_sequence=["#1f3a5f"])
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.histogram(filtered, x="failures", color=TARGET_COLUMN, barmode="group",
                            title="Prior Failures vs. At-Risk Status", labels={TARGET_COLUMN: "At Risk"},
                            color_discrete_sequence=["#1f3a5f", "#c0392b"])
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    numeric_cols = ["age", "Medu", "Fedu", "traveltime", "studytime", "failures",
                     "famrel", "freetime", "goout", "Dalc", "Walc", "health",
                     "absences", "G1", "G2", "G3"]
    corr = filtered[numeric_cols].corr()
    fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                     title="Feature Correlation Matrix")
    st.plotly_chart(fig, use_container_width=True)
