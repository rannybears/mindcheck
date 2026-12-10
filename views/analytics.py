import streamlit as st
import plotly.express as px

from scripts.settings import LABELS
from utils.data_loader import data
from utils.visualization import COLORS, MINIMUM, correlation_figure, distribution, distribution_chart, group_scores

FILTERS = {"Age": "Age group", "Gender": "Gender", "University": "University",
           "Department": "Department", "Academic_Year": "Academic year",
           "Current_CGPA": "CGPA range", "waiver_or_scholarship": "Scholarship or waiver"}
SCORES = [f"{outcome} Value" for outcome in LABELS]

def render():
    st.title("Mental health analytics")
    st.caption("Recorded scores and labels from Bangladeshi university survey records. Survey scoring discrepancies are documented in the project report.")
    try:
        frame = data()
    except (OSError, ValueError):
        st.warning("Run the data pipeline to prepare the analytics dashboard.")
        return
    filtered = frame
    with st.expander("Filter survey records", expanded=True):
        columns = st.columns(3)
        for i, (field, title) in enumerate(FILTERS.items()):
            counts = frame[field].value_counts()
            options = counts[counts >= MINIMUM].index.sort_values()
            selected = columns[i % 3].multiselect(title, options, placeholder="All groups")
            if selected:
                filtered = filtered[filtered[field].isin(selected)]
    if len(filtered) < MINIMUM:
        st.info(f"Choose broader filters to view results. A group needs at least {MINIMUM} records.")
        return

    cards = st.columns(4)
    cards[0].metric("Survey records", f"{len(filtered):,}")
    for column, score in zip(cards[1:], SCORES):
        values = filtered[score].dropna()
        column.metric(f"Mean {score.split()[0].lower()} score",
                      f"{values.mean():.1f}" if len(values) >= MINIMUM else "Unavailable")
    tabs = st.tabs(["Recorded outcomes", "Student groups", "Score comparisons"])
    with tabs[0]:
        for column, outcome in zip(st.columns(3), LABELS):
            labels = filtered[f"{outcome} Label"]
            column.plotly_chart(distribution_chart(labels, outcome), use_container_width=True)
            visible = distribution(labels)
            if not visible.empty and visible.iloc[0]["Group"] != "Combined small groups":
                largest = visible.iloc[0]
                column.caption(f"Most frequent displayed label: {largest['Group']} ({largest['Percent']:.1f}%).")
        st.caption("Percentages use all known labels within the current filters. Small categories may be combined or suppressed.")
    with tabs[1]:
        field = st.selectbox("Student characteristic", FILTERS, format_func=FILTERS.get)
        st.plotly_chart(distribution_chart(filtered[field], FILTERS[field]), use_container_width=True)
    with tabs[2]:
        options = ["Academic_Year", "Current_CGPA", "waiver_or_scholarship"]
        group = st.selectbox("Compare scores by", options, format_func=FILTERS.get)
        summaries = group_scores(filtered, group, SCORES)
        if summaries.empty:
            st.info("Broaden the filters to compare these groups.")
        else:
            st.plotly_chart(px.bar(summaries, x="Mean", y=group, color="Outcome", barmode="group",
                                   hover_data=["Records"], color_discrete_sequence=COLORS,
                                   labels={group: FILTERS[group], "Mean": "Mean recorded score"}), use_container_width=True)
        st.plotly_chart(correlation_figure(filtered, SCORES), use_container_width=True)
        st.caption("Correlation measures how scores vary together. These observational survey records cannot establish cause and effect.")

render()
