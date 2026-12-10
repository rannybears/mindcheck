"""Compare source scores with scoring hypotheses without changing outcomes."""
import pandas as pd

from scripts.settings import CLEAN, RESULTS, SCALES, write_json
from utils.scoring import PSS_REVERSED, interpretation

def compare(frame):
    report = {
        "scope": "Cleaned records. CSV line numbers refer to the original source index plus two when run in the pipeline.",
        "documentation_discrepancies": [
            "Archive dictionary and merge example describe DASS depression items and 1?4 responses.",
            "The full CSV contains PHQ1?PHQ9 and the item ranges recorded below.",
            "PSS categories use candidate thresholds 14 and 27 for the data audit only. These are not clinical cutoffs.",
            "PHQ source labels No Depression and Minimal Depression are treated as compatible with the standard 0?4 band for the audit only.",
        ],
        "outcomes": {},
    }
    issues = []
    for outcome, (prefix, count, _) in SCALES.items():
        items = frame[[f"{prefix}{i}" for i in range(1, count + 1)]]
        recorded = frame[f"{outcome} Value"]
        labels = frame[f"{outcome} Label"]
        candidates = {"as_stored_sum": items.sum(axis=1, min_count=count)}
        if outcome == "Stress":
            reversed_items = [f"PSS{i}" for i in PSS_REVERSED]
            adjusted = items.copy()
            adjusted[reversed_items] = 4 - adjusted[reversed_items]
            candidates["reverse_positive_items_then_sum"] = adjusted.sum(axis=1, min_count=count)
        def candidate_label(total):
            if outcome == "Stress":
                return "Low" if total < 14 else "Moderate" if total < 27 else "High"
            instrument = "GAD-7" if outcome == "Anxiety" else "PHQ-9"
            return interpretation(instrument, total).casefold()
        canonical = labels if outcome == "Stress" else labels.str.lower().str.replace(" depression", "", regex=False)
        if outcome == "Depression":
            canonical = canonical.replace({"no": "minimal"})
        entry = {
            "item_ranges": {column: [int(items[column].min()), int(items[column].max())]
                            if items[column].notna().any() else [None, None] for column in items},
            "checks": {},
        }
        def record(check, observed, expected):
            comparable = observed.notna() & expected.notna()
            mismatch = comparable & observed.ne(expected).fillna(False)
            for index in frame.index[mismatch]:
                issues.append((index + 2, outcome, check, observed.loc[index], expected.loc[index]))
            entry["checks"][check] = {"compared": int(comparable.sum()), "mismatches": int(mismatch.sum()),
                                       "not_comparable": int((~comparable).sum())}
        record("label_vs_recorded_score", canonical, recorded.map(candidate_label, na_action="ignore"))
        for name, inferred in candidates.items():
            record(name, recorded, inferred)
            record(f"label_vs_{name}", canonical, inferred.map(candidate_label, na_action="ignore"))
        report["outcomes"][outcome] = entry
    return report, pd.DataFrame(issues, columns=["csv_line", "outcome", "check", "observed", "expected"])

def audit(frame):
    report, issues = compare(frame)
    write_json(RESULTS / "scoring_audit.json", report)
    issues.to_csv(RESULTS / "scoring_mismatches.csv", index=False)
    return report

if __name__ == "__main__":
    from scripts.inspect_data import load_raw
    from scripts.preprocess import clean
    print(audit(clean(load_raw())[0]))
