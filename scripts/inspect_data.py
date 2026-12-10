"""Load the original schema and report the shape and data quality."""
import pandas as pd

from scripts.settings import COLUMNS, FEATURES, RAW, RESULTS, write_json

def load_raw(path=RAW):
    frame = pd.read_csv(path, encoding="utf-8-sig", skip_blank_lines=False,
                        keep_default_na=False)
    if list(frame.columns) != COLUMNS:
        raise ValueError("The CSV columns differ from the documented full dataset schema.")
    return frame.replace(r"^\s*$", float("nan"), regex=True)

def inspect(frame):
    nonempty = frame.dropna(how="all")
    return {
        "rows": len(frame), "columns": len(frame.columns),
        "empty_rows": len(frame) - len(nonempty),
        "exact_duplicate_rows": int(nonempty.duplicated().sum()),
        "universities": int(nonempty.University.nunique()),
        "departments": int(nonempty.Department.nunique()),
        "column_types_on_load": frame.dtypes.astype(str).to_dict(),
        "missing_by_column": frame.isna().sum().to_dict(),
        "categories": {c: sorted(nonempty[c].dropna().astype(str).unique()) for c in FEATURES},
    }

if __name__ == "__main__":
    report = inspect(load_raw())
    write_json(RESULTS / "data_inspection.json", report)
    print(report)
