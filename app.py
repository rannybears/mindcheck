"""MindCheck Streamlit entry point."""
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="MindCheck", page_icon="??", layout="wide")
pages = [
    st.Page("views/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("views/assessment.py", title="Assessments", icon=":material/checklist:"),
    st.Page("views/analytics.py", title="Analytics", icon=":material/bar_chart:"),
    st.Page("views/model_performance.py", title="Model performance", icon=":material/science:"),
    st.Page("views/recommendations.py", title="Wellness", icon=":material/eco:"),
    st.Page("views/support.py", title="Support", icon=":material/volunteer_activism:"),
    st.Page("views/about.py", title="About", icon=":material/info:"),
]

current_page = st.navigation(pages, position="hidden")
st.html(Path(__file__).with_name("styles.css"))
with st.container(key="top_navigation"):
    for page in pages:
        st.page_link(page, label=page.title, icon=page.icon)

current_page.run()
