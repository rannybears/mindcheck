"""Evaluate frozen candidates on their persisted holdout and export results."""
import joblib
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, classification_report,
                             confusion_matrix, f1_score, precision_score, recall_score)

from scripts.settings import LABELS, MODELS, RESULTS, write_json
from scripts.train_models import SEED, predictors, read_clean_for_modeling

def evaluate(frame, catalog):
    rows = []
    comparison = {}
    for outcome, splits in catalog.items():
        target = f"{outcome} Label"
        test = frame.loc[splits["test_ids"]]
        truth = test[target]
        labels = [label for label in LABELS[outcome] if label in set(truth)]
        comparison[outcome] = {
            "target": target, "train_size": len(splits["train_ids"]), "test_size": len(test),
            "cv_folds": splits["folds"], "labels": labels,
            "training_classes": frame.loc[splits["train_ids"], target].value_counts().to_dict(),
            "testing_classes": truth.value_counts().to_dict(),
            "experiments": {},
        }
        for experiment, entry in splits["experiments"].items():
            x = predictors(test, entry["features"])
            summary = {key: value for key, value in entry.items() if key != "candidates"}
            summary["candidates"] = {}
            for name, candidate in entry["candidates"].items():
                model = candidate["pipeline"]
                prediction = model.predict(x)
                metrics = {
                    "accuracy": accuracy_score(truth, prediction),
                    "balanced_accuracy": balanced_accuracy_score(truth, prediction),
                    "macro_precision": precision_score(truth, prediction, labels=labels, average="macro", zero_division=0),
                    "macro_recall": recall_score(truth, prediction, labels=labels, average="macro", zero_division=0),
                    "macro_f1": f1_score(truth, prediction, labels=labels, average="macro", zero_division=0),
                    "weighted_f1": f1_score(truth, prediction, labels=labels, average="weighted", zero_division=0),
                }
                summary["candidates"][name] = {
                    "validation": candidate["validation"], "test": metrics,
                    "confusion_matrix": confusion_matrix(truth, prediction, labels=labels).tolist(),
                    "classification_report": classification_report(truth, prediction, labels=labels,
                                                                   output_dict=True, zero_division=0),
                }
                rows.append({"outcome": outcome, "experiment": experiment, "model": name,
                             "selected": name == entry["selected"],
                             "cv_macro_f1": candidate["validation"]["f1_macro"]["mean"], **metrics})
            selected = entry["selected"]
            if selected != "Dummy":
                importance = permutation_importance(entry["candidates"][selected]["pipeline"],
                                                    x, truth, n_repeats=6, random_state=SEED, scoring="f1_macro")
                summary["feature_importance"] = dict(zip(entry["features"], importance.importances_mean.tolist()))
            comparison[outcome]["experiments"][experiment] = summary
    write_json(RESULTS / "model_comparison.json", comparison)
    table = pd.DataFrame(rows)
    table.to_csv(RESULTS / "model_metrics.csv", index=False)
    return table

if __name__ == "__main__":
    print(evaluate(read_clean_for_modeling(), joblib.load(MODELS / "training_bundle.joblib")).to_string(index=False))
