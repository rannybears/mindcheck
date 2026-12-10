# MindCheck

MindCheck is a local Streamlit project for university-level data science. It combines an audit of a Bangladeshi student mental health dataset, exploratory analysis, a comparison of classification models, voluntary wellness screeners, and Philippine support resources.

## Run locally on Windows

Use Python 3.11 or 3.12. In PowerShell, open the project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/run_pipeline.py
python -m streamlit run app.py
```

If the default Python is newer, use `py -3.12 -m venv .venv` or invoke the full path to your Python 3.12 executable. If PowerShell blocks activation, replace `python` with `.\.venv\Scripts\python.exe` in the remaining commands.

For this prepared workspace, launch directly with `.\.venv\Scripts\python.exe -m streamlit run app.py`.

Place `diu-extended-mental-health.zip` beside `app.py`. The [Zenodo release](https://zenodo.org/records/17389336) contains the full archive. Existing raw data can be reused offline. An alternate archive may be supplied with `--archive`. Dataset and evaluation pages are populated after the pipeline runs.

## Verify and explore

See the [file-by-file guide](docs/file_guide.md) to find the code, data, or documentation you need.

```powershell
python -m pytest -q
python -m nbconvert --to notebook --execute notebooks/exploratory_data_analysis.ipynb --output-dir results --output executed_eda.ipynb
```

For an interactive notebook, open the source notebook in VS Code using this project's virtual-environment kernel. To run stages separately from the repository root, use `python -m scripts.fetch_data`, `python -m scripts.inspect_data`, `python -m scripts.preprocess`, `python -m scripts.audit_scores`, `python -m scripts.train_models`, and `python -m scripts.evaluate_models` in that order.

- `scripts/` holds the offline pipeline and artifacts are generated under `data/`, `models/`, and `results/`.
- `views/` holds the seven Streamlit pages and `utils/` holds shared scoring and visualization functions.
- [Technical report](docs/technical_report.md), [methodology](docs/methodology.md), [model card](docs/model_card.md), [user guide](docs/user_guide.md), and [defense notes](docs/project_defense.md) explain the study.

## Troubleshooting and deployment

- A missing ZIP or CSV requires the full Zenodo archive. Keep the existing raw CSV as a backup before changing sources.
- A missing module usually means the command is using a different interpreter. Check `python --version` and `python -m pip show streamlit`.
- If port 8501 is in use, add `--server.port 8502` when starting Streamlit.
- For local deployment, prepare artifacts on the same machine and start the app through Streamlit. The assessment and support pages can run before the dataset artifacts are prepared. External support links require internet access.
- Use locally generated Joblib files only. Generated row-level data and mismatch listings are for private project analysis. Keep them outside any public application downloads. A public deployment requires a separate review of small-group disclosure and hosting configuration.

## Dataset attribution

Sarker, O., and Riad, B. S. H. (2025). *Extended Mental Health Dataset for Anxiety, Stress, and Depression among University Students*. [Zenodo](https://doi.org/10.5281/zenodo.17389336) ? [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Based on Syeed et al. (2024), *A comprehensive standardized dataset on Mental Health Problems (MHPs) of University Students*. [Figshare](https://doi.org/10.6084/m9.figshare.25771164.v1).

MindCheck is for education and awareness. Screening results require professional interpretation, and experimental models are intended for aggregate research.
