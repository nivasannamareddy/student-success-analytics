"""Entry point for the Student Success Analytics Streamlit application.

Run with: streamlit run app.py
"""

import streamlit as st

st.set_page_config(
    page_title="Student Success Analytics",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main-header {font-size: 2rem; font-weight: 700; color: #1f3a5f; margin-bottom: 0;}
    .sub-header {font-size: 1.05rem; color: #5a6b7d; margin-top: 0;}
    div[data-testid="stMetricValue"] {font-size: 1.6rem; color: #1f3a5f;}
    .disclaimer-box {background-color: #fff8e6; border-left: 4px solid #e6a817; padding: 0.9rem 1.1rem; border-radius: 4px; font-size: 0.92rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<p class="main-header">AI-Powered Student Success and Early Intervention System</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-header">Decision-support analytics for early identification of academic risk — '
    'Chicago Education Advocacy Cooperative (ChiEAC) Data Science Fellowship project</p>',
    unsafe_allow_html=True,
)

st.markdown("---")

st.markdown(
    """
    ### Welcome

    This application supports educators and advisors in identifying students
    who may benefit from additional academic support, using the publicly
    available **UCI Student Performance Dataset**.

    Use the navigation menu on the left to explore:

    - **Executive Overview** — dataset-wide metrics and key insights
    - **Student Analytics** — interactive exploration of performance patterns
    - **Individual Prediction** — single-student risk estimate with explanations
    - **Batch Prediction** — upload a CSV for bulk scoring
    - **Model Performance** — model comparison, evaluation metrics, fairness audit
    - **Project Information** — objectives, methodology, and responsible-use notes
    """
)

st.markdown(
    '<div class="disclaimer-box"><strong>Important:</strong> This tool produces '
    'statistical, decision-support estimates derived from a historical dataset of '
    'Portuguese secondary students. It is not validated on any specific organization\'s '
    'students, does not predict confirmed dropout, and must not be used as the sole '
    'basis for any consequential decision about a student. All predictions require '
    'human review.</div>',
    unsafe_allow_html=True,
)
