"""Train candidates using training-fold macro F1 and a shared holdout."""
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier

from scripts.settings import CLEAN, FEATURES, LABELS, MODELS, RESULTS, write_json

SEED = 42
EXPERIMENTS = {"Full features": FEATURES,
               "Without gender and university": tuple(c for c in FEATURES if c not in ("Gender", "University"))}

def estimators():
    return {
        "Dummy": DummyClassifier(strategy="most_frequent"),
        "Logistic regression": LogisticRegression(class_weight="balanced", max_iter=1000, random_state=SEED),
        "Decision tree": DecisionTreeClassifier(max_depth=6, min_samples_leaf=8, class_weight="balanced", random_state=SEED),
        "Random forest": RandomForestClassifier(n_estimators=120, max_depth=10,
                                                min_samples_leaf=4, class_weight="balanced", random_state=SEED),
    }

def predictors(frame, features):
    return frame[list(features)].astype(object).fillna(np.nan)

def read_clean_for_modeling():
    return pd.read_csv(CLEAN).drop_duplicates().reset_index(drop=True)

def make_pipeline(model, features):
    categorical = Pipeline([("impute", SimpleImputer(strategy="constant", fill_value="Missing", keep_empty_features=True)),
                            ("encode", OneHotEncoder(handle_unknown="ignore"))])
    return Pipeline([("preprocessing", ColumnTransformer([("categorical", categorical, list(features))])),
                     ("classifier", model)])

def training_data(frame, target):
    eligible = frame.index[frame[target].notna()]
    y = frame.loc[eligible, target]
    if y.nunique() < 2 or y.value_counts().min() < 4:
        raise ValueError(f"{target} needs at least two classes with four or more records each.")
    test_size = max(int(np.ceil(len(y) * 0.2)), y.nunique())
    train, test = train_test_split(eligible, test_size=test_size, stratify=y, random_state=SEED)
    folds = min(5, int(frame.loc[train, target].value_counts().min()))
    return list(map(int, train)), list(map(int, test)), folds

def train(frame):
    catalog = {}
    MODELS.mkdir(parents=True, exist_ok=True)
    for outcome in LABELS:
        target = f"{outcome} Label"
        train_ids, test_ids, folds = training_data(frame, target)
        training = frame.loc[train_ids]
        cv = StratifiedKFold(n_splits=folds, shuffle=True, random_state=SEED)
        catalog[outcome] = {"train_ids": train_ids, "test_ids": test_ids, "folds": folds, "experiments": {}}
        for experiment, features in EXPERIMENTS.items():
            x = predictors(training, features)
            y = training[target]
            candidates = {}
            for name, estimator in estimators().items():
                model = make_pipeline(estimator, features)
                validation = cross_validate(model, x, y, cv=cv,
                                            scoring=["accuracy", "balanced_accuracy", "f1_macro", "f1_weighted"],
                                            error_score="raise")
                model.fit(x, y)
                candidates[name] = {
                    "validation": {metric.removeprefix("test_"): {"mean": float(values.mean()),
                                                                  "sd": float(values.std()),
                                                                  "folds": values.tolist()}
                                   for metric, values in validation.items() if metric.startswith("test_")},
                    "pipeline": model,
                }
            selected = max(candidates, key=lambda name: candidates[name]["validation"]["f1_macro"]["mean"])
            suffix = "" if experiment == "Full features" else "_reduced"
            file = f"{outcome.lower()}{suffix}_model.joblib"
            joblib.dump(candidates[selected]["pipeline"], MODELS / file)
            catalog[outcome]["experiments"][experiment] = {
                "features": list(features), "selected": selected, "model_file": file,
                "candidates": candidates,
            }
        print(f"Trained {outcome}: {len(train_ids)} training, {len(test_ids)} held out", flush=True)
    joblib.dump(catalog, MODELS / "training_bundle.joblib")
    write_json(RESULTS / "splits.json", {target: {key: value for key, value in item.items()
                                                if key != "experiments"} for target, item in catalog.items()})
    return catalog

if __name__ == "__main__":
    train(read_clean_for_modeling())
