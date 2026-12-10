"""Shared paths and the source CSV schema."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/mental_health.csv"
CLEAN = ROOT / "data/processed/cleaned_mental_health.csv"
RESULTS = ROOT / "results"
MODELS = ROOT / "models"
FEATURES = ("Age", "Gender", "University", "Department", "Academic_Year",
            "Current_CGPA", "waiver_or_scholarship")
SCALES = {"Stress": ("PSS", 10, 4), "Anxiety": ("GAD", 7, 3),
          "Depression": ("PHQ", 9, 3)}
LABELS = {"Stress": ("Low", "Moderate", "High"),
          "Anxiety": ("Minimal", "Mild", "Moderate", "Severe"),
          "Depression": ("No Depression", "Minimal Depression", "Mild Depression",
                         "Moderate Depression", "Moderately Severe Depression", "Severe Depression")}
COLUMNS = list(FEATURES)
for outcome, (prefix, count, _) in SCALES.items():
    COLUMNS.extend([f"{prefix}{i}" for i in range(1, count + 1)])
    COLUMNS.extend([f"{outcome} Value", f"{outcome} Label"])

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
