"""Aggregate-only graphics with minimum-sized displayed groups."""
import pandas as pd
import plotly.express as px

MINIMUM = 10
COLORS = ["#52796F", "#69729D", "#AD785E", "#416077", "#7A5376", "#6E772F"]

def distribution(values):
    counts = values.dropna().value_counts()
    small = counts[counts < MINIMUM]
    visible = counts[counts >= MINIMUM].copy()
    if small.sum() >= MINIMUM:
        visible.loc["Combined small groups"] = small.sum()
    elif not small.empty:
        # Suppress a second cell so a displayed total cannot isolate a lone small remainder.
        visible = visible.iloc[:-1]
    table = visible.rename_axis("Group").reset_index(name="Records")
    table["Percent"] = 100 * table["Records"] / max(int(counts.sum()), 1)
    return table

def distribution_chart(values, title):
    return distribution_table_chart(distribution(values), title)

def distribution_table_chart(table, title):
    return px.bar(table, x="Percent", y="Group", orientation="h", title=title,
                  hover_data={"Records": True, "Percent": ":.1f"},
                  labels={"Percent": "Percent of known records"}, color_discrete_sequence=COLORS)

def group_scores(frame, group, scores):
    summaries = []
    for score in scores:
        table = frame.groupby(group)[score].agg(Records="count", Mean="mean").reset_index()
        table["Outcome"] = score.replace(" Value", "")
        summaries.append(table[table["Records"] >= MINIMUM])
    return pd.concat(summaries, ignore_index=True)

def correlation_figure(frame, scores):
    correlation = frame[scores].corr(min_periods=MINIMUM)
    return px.imshow(correlation, zmin=-1, zmax=1, text_auto=".2f", color_continuous_scale="RdBu_r",
                     labels={"color": "Pearson r"}, aspect="auto")
