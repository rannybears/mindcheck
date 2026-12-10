"""Clean a copy while keeping the source schema and recorded outcomes."""
import pandas as pd

from scripts.inspect_data import load_raw
from scripts.settings import CLEAN, FEATURES, LABELS, RESULTS, SCALES, write_json

def normalize_label(outcome, value):
    aliases = {label.casefold(): label for label in LABELS[outcome]}
    if outcome == "Stress":
        aliases.update({"low stress": "Low", "moderate stress": "Moderate",
                        "high perceived stress": "High", "high stress": "High"})
    if outcome == "Anxiety":
        aliases.update({f"{label.lower()} anxiety": label for label in LABELS[outcome]})
    return aliases.get(str(value).strip().casefold())

def clean(frame):
    nonempty = frame.dropna(how="all")
    data = nonempty.drop_duplicates().copy()
    invalid_numeric = {}
    unknown_labels = {}
    for column in FEATURES:
        values = data[column].astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
        canonical = values.groupby(values.str.casefold()).agg(lambda group: group.mode().iloc[0])
        data[column] = values.str.casefold().map(canonical)
    for outcome, (prefix, count, maximum) in SCALES.items():
        limits = {f"{prefix}{i}": maximum for i in range(1, count + 1)}
        limits[f"{outcome} Value"] = count * maximum
        for column, limit in limits.items():
            numeric = pd.to_numeric(data[column], errors="coerce")
            valid = numeric.between(0, limit) & numeric.mod(1).eq(0)
            invalid_numeric[column] = int((data[column].notna() & ~valid).sum())
            data[column] = numeric.where(valid).astype("Int64")
        column = f"{outcome} Label"
        standard = data[column].map(lambda value: normalize_label(outcome, value))
        unknown_labels[column] = sorted(data.loc[standard.isna(), column].dropna().unique())
        data[column] = standard
    duplicates = len(nonempty) - len(data)
    return data, {
        "rows_retained": len(data), "empty_rows_removed": len(frame) - len(nonempty),
        "exact_duplicates_removed": duplicates,
        "duplicate_rationale": "Remove redundant full-row copies before splitting. Without respondent IDs, distinct respondents with identical answers cannot be distinguished.",
        "remaining_duplicate_rows_after_normalization": int(data.duplicated().sum()),
        "invalid_numeric_counts": invalid_numeric, "unknown_label_values": unknown_labels,
        "missing_after_cleaning": data.isna().sum().to_dict(),
        "column_mapping": {column: column for column in data},
        "missing_policy": "Missing numeric values stay missing. ML excludes missing targets and imputes missing predictors inside training folds.",
    }

def prepare(raw):
    frame, report = clean(raw)
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(CLEAN, index=False)
    write_json(RESULTS / "data_quality_report.json", report)
    return frame

if __name__ == "__main__":
    print(prepare(load_raw()).shape)
