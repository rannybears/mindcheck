"""Acquire, inspect, clean, audit, train and evaluate the full source data."""
import argparse
import sys
from pathlib import Path

# Support both python scripts/run_pipeline.py and python -m scripts.run_pipeline.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.audit_scores import audit
from scripts.evaluate_models import evaluate
from scripts.fetch_data import acquire
from scripts.inspect_data import inspect, load_raw
from scripts.preprocess import prepare
from scripts.settings import RESULTS, write_json
from scripts.train_models import read_clean_for_modeling, train

def main(archive=None):
    write_json(RESULTS / "data_source.json", acquire(archive))
    raw = load_raw()
    report = inspect(raw)
    write_json(RESULTS / "data_inspection.json", report)
    print(f"Loaded {report['rows']} rows and {report['columns']} columns", flush=True)
    # Reset after auditing so persisted split indices match the cleaned CSV.
    audited = prepare(raw)
    audit(audited)
    frame = read_clean_for_modeling()
    print(evaluate(frame, train(frame)).to_string(index=False))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    main(parser.parse_args().archive)
