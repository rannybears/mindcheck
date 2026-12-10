import json

import pandas as pd
import streamlit as st

from scripts.settings import LABELS, RESULTS
from utils.data_loader import data
from utils.instruments import ITEMS
from utils.visualization import distribution, distribution_table_chart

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
    try:
        summary = json.loads((RESULTS / "home_summary.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        summary = None
else:
    summary = {
        "records": len(frame),
        "universities": frame.University.nunique(),
        "departments": frame.Department.nunique(),
        "distributions": {outcome: distribution(frame[f"{outcome} Label"]).to_dict("records")
                          for outcome in LABELS},
    }

if summary is not None:
    st.header("The research dataset")
    st.caption("University survey records from Bangladesh")
    columns = st.columns(4)
    for column, label, value in zip(columns, ("Cleaned records", "Universities", "Departments", "Available assessments"),
                                    (summary["records"], summary["universities"], summary["departments"], len(ITEMS))):
        with column.container(border=True):
            st.metric(label, f"{value:,}")
    for column, outcome in zip(st.columns(3), LABELS):
        table = pd.DataFrame(summary["distributions"][outcome], columns=["Group", "Records", "Percent"])
        column.plotly_chart(distribution_table_chart(table, outcome), use_container_width=True)

st.page_link("views/support.py", label="Find mental health support")
