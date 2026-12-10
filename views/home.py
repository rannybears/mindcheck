import streamlit as st

from scripts.settings import LABELS
from utils.data_loader import data
from utils.instruments import ITEMS
from utils.visualization import distribution_chart

with st.container(border=True, key="home_intro"):
    st.title("MindCheck")
    st.write("Reflect on your well-being, explore student mental health research, or find professional support.")
    actions = st.columns(2)
    actions[0].page_link("views/assessment.py", label="Explore assessments", icon=":material/checklist:")
    actions[1].page_link("views/analytics.py", label="Explore the data", icon=":material/bar_chart:")

st.caption("For education and awareness. A questionnaire score cannot diagnose a mental health condition. If stress or mood changes are affecting your daily life, a qualified professional can help.")
try:
    frame = data()
except (OSError, ValueError):
    st.warning("The dataset dashboard is unavailable. Run the data pipeline from the project folder to prepare it.")
else:
    st.header("The research dataset")
    st.caption("University survey records from Bangladesh")
    columns = st.columns(4)
    for column, label, value in zip(columns, ("Cleaned records", "Universities", "Departments", "Available assessments"),
                                    (len(frame), frame.University.nunique(), frame.Department.nunique(), len(ITEMS))):
        with column.container(border=True):
            st.metric(label, f"{value:,}")
    for column, outcome in zip(st.columns(3), LABELS):
        column.plotly_chart(distribution_chart(frame[f"{outcome} Label"], outcome), use_container_width=True)

st.page_link("views/support.py", label="Find mental health support")
