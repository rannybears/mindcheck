"""Read generated aggregates and source data inside the app server only."""
import json
import pandas as pd
import streamlit as st

from scripts.settings import CLEAN, RESULTS

@st.cache_data
def _read_data(path, modified):
    return pd.read_csv(path)

@st.cache_data
def _read_results(path, modified):
    return json.loads(path.read_text(encoding="utf-8"))

def data():
    return _read_data(CLEAN, CLEAN.stat().st_mtime_ns)

def results():
    path = RESULTS / "model_comparison.json"
    return _read_results(path, path.stat().st_mtime_ns)
