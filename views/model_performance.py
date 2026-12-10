import pandas as pd
import plotly.express as px
import streamlit as st

from utils.data_loader import results
from utils.visualization import COLORS

def render():
    st.title("Machine learning performance")
    st.write("Compare research models trained to reproduce recorded survey labels using academic and demographic features.")
    try:
        report = results()
    except (OSError, ValueError):
        st.warning("Evaluation results are unavailable. Run the data pipeline to generate them.")
        return
    outcome = st.selectbox("Classification task", list(report))
    details = report[outcome]
    experiment = st.radio("Feature experiment", list(details["experiments"]), horizontal=True)
    group = details["experiments"][experiment]
    st.caption(f"Target ? {details['target']}")
    st.write("**Features**  " + ", ".join(group["features"]))
    metrics = st.columns(3)
    metrics[0].metric("Training records", details["train_size"])
    metrics[1].metric("Held-out records", details["test_size"])
    metrics[2].metric("Selected by CV macro F1", group["selected"])
    classes = pd.DataFrame({"Training": details["training_classes"], "Holdout": details["testing_classes"]})
    st.dataframe(classes.loc[details["labels"]], use_container_width=True)
    table = pd.DataFrame({name: model["test"] for name, model in group["candidates"].items()}).T
    st.subheader("Held-out performance")
    st.dataframe(table.round(3), use_container_width=True)
    chart = table[["accuracy", "macro_f1", "weighted_f1"]].rename_axis("Model").reset_index()
    st.plotly_chart(px.bar(chart, x="Model", y=["accuracy", "macro_f1", "weighted_f1"],
                          barmode="group", range_y=[0, 1], color_discrete_sequence=COLORS,
                          labels={"value": "Held-out score", "variable": "Metric"}), use_container_width=True)
    st.caption("Accuracy is the share of correct predictions. Precision asks how often predictions of a class are correct. "
               "Recall asks how often actual cases are found. Balanced accuracy averages recall across classes. "
               "Macro F1 weights every class equally, and weighted F1 gives frequent classes more influence.")
    selected_comparison = pd.DataFrame([
        {"Feature set": name, "Selected model": entry["selected"],
         "Holdout macro F1": entry["candidates"][entry["selected"]]["test"]["macro_f1"]}
        for name, entry in details["experiments"].items()
    ])
    st.subheader("Effect of removing gender and university")
    st.dataframe(selected_comparison.round(3), hide_index=True, use_container_width=True)
    st.subheader(f"{details['cv_folds']}-fold training validation")
    validation = pd.DataFrame({name: {metric: f"{stats['mean']:.3f} ? {stats['sd']:.3f}"
                               for metric, stats in model["validation"].items()}
                               for name, model in group["candidates"].items()}).T
    st.dataframe(validation, use_container_width=True)
    model_name = st.selectbox("Inspect confusion matrix and per-class metrics", list(group["candidates"]),
                              index=list(group["candidates"]).index(group["selected"]))
    model = group["candidates"][model_name]
    st.plotly_chart(px.imshow(model["confusion_matrix"], x=details["labels"], y=details["labels"],
                              text_auto=True, aspect="auto", color_continuous_scale="Teal",
                              labels={"x": "Predicted label", "y": "Recorded label", "color": "Records"}),
                    use_container_width=True)
    class_report = pd.DataFrame({k: model["classification_report"][k] for k in details["labels"]}).T
    st.dataframe(class_report.round(3), use_container_width=True)
    if "feature_importance" in group:
        importance = pd.Series(group["feature_importance"], name="Macro F1 decrease").sort_values()
        st.subheader("Permutation importance for selected model")
        st.plotly_chart(px.bar(importance, orientation="h", color_discrete_sequence=COLORS), use_container_width=True)
        st.caption("A decrease shows how much the held-out score changes when one feature is shuffled. Correlated features can affect these estimates.")
    with st.expander("Algorithms and limitations"):
        st.markdown("- **Dummy** predicts the most frequent training label.\n"
                    "- **Logistic regression** estimates class probabilities from weighted inputs.\n"
                    "- **Decision tree** learns a sequence of splits.\n"
                    "- **Random forest** combines many randomized decision trees.")
        st.write("Both feature experiments use the same holdout for each outcome. The holdout comes from the same dataset, "
                 "so removing university and gender does not test on a new population. Results depend on the recorded labels and cannot support "
                 "clinical conclusions or decisions about individual students.")

render()
