"""Project Information — objectives, dataset attribution, architecture,
methodology, and responsible-AI/intended-use notes."""

import streamlit as st

st.set_page_config(page_title="Project Information", page_icon="ℹ️", layout="wide")

st.title("Project Information")

st.subheader("Project Objectives")
st.markdown(
    """
    This is a Data Science Fellowship project built in the context of the
    **Chicago Education Advocacy Cooperative (ChiEAC)**, exploring whether
    academic, attendance, and engagement data can support early identification
    of students who may benefit from additional academic support.

    The system is designed as a **decision-support tool for school staff**,
    not an automated system for making consequential decisions about students.
    """
)

st.subheader("Dataset Attribution")
st.markdown(
    """
    **UCI Student Performance Dataset** — P. Cortez and A. Silva, "Using Data
    Mining to Predict Secondary School Student Performance," Proceedings of
    5th FUture BUsiness TEChnology Conference (FUBUTEC 2008), pp. 5-12, 2008.

    Source: https://archive.ics.uci.edu/dataset/320/student+performance
    (CC BY 4.0 license — see `data/SOURCES.md` for full attribution).

    Data was collected from two secondary schools in Portugal during the
    2005-2006 school year and does not represent any current U.S. student
    population.
    """
)

st.subheader("System Architecture")
st.markdown(
    """
    ```mermaid
    flowchart LR
        A[UCI Raw CSVs] --> B[Data Validation & Cleaning]
        B --> C[Feature Engineering]
        C --> D[Train/Test Split\\n(leakage-safe, grouped)]
        D --> E[Model Training &\\nSelection]
        E --> F[Trained Pipeline\\n(Joblib)]
        F --> G[Streamlit Dashboard]
        F --> H[FastAPI Service]
        G --> I[SQLite Prediction Log]
        H --> I
    ```
    """
)

st.subheader("Methodology Summary")
st.markdown(
    """
    1. Combine math and Portuguese course records; identify and group
       overlapping students to prevent train/test leakage.
    2. Derive a binary `at_risk` target from the documented G3 < 10 pass
       threshold.
    3. Define two scenarios: **early-stage** (no grades available) and
       **later-stage** (G1 and G2 available, G3 excluded).
    4. Train and compare Dummy, Logistic Regression, Random Forest, Gradient
       Boosting, XGBoost, and LightGBM classifiers with 5-fold cross-validation,
       class-imbalance handling, and hyperparameter search.
    5. Select the best model per scenario by validation PR-AUC and evaluate
       once on a held-out test set.
    6. Generate SHAP-based explanations and a subgroup fairness audit.
    """
)

st.subheader("Responsible AI Considerations")
st.markdown(
    """
    - Sensitive attributes (sex, address, family structure) are evaluated for
      fairness but are **not** used as predictive inputs to the operational
      model.
    - All predictions carry statistical uncertainty and are intended for
      human review, not automated action.
    - This dataset's population, time period, and grading scale differ
      substantially from any current U.S. school context; results should be
      interpreted as a methodology demonstration, not a validated tool for
      any specific student population.
    - No personally identifying student information is collected, stored, or
      displayed by this application.
    """
)

st.subheader("Intended Use and Limitations")
st.markdown(
    """
    **Intended use:** demonstrating an end-to-end, responsibly-scoped ML
    workflow for early academic-risk identification, suitable for technical
    review and as a template for adaptation to an organization's own data.

    **Not intended for:** dropout prediction, disciplinary decisions,
    resource allocation without human review, or deployment against any
    organization's real students without independent validation on that
    population's data.
    """
)
