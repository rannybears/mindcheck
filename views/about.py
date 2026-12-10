import streamlit as st

st.title("About MindCheck")
st.subheader("A Web-Based Mental Health Analysis and Wellness Recommendation System for University Students Using Machine Learning")
st.write("MindCheck explores self-reported mental health indicators in a Bangladeshi university dataset and makes educational screening and support information available to students.")
st.markdown("""
**Method.** Acquire and inspect the full CSV, clean a copy, audit score consistency, visualize aggregate data, and compare Dummy, logistic regression, decision tree, and random forest models using training cross-validation and a separate holdout.

**Tools.** Python, Pandas, NumPy, Scikit-learn, Joblib, Streamlit, Plotly, Matplotlib, and Seaborn.

**Privacy and limitations.** Screening answers stay in the active session. The public pages show aggregate survey information. The research models have no clinical validation and are unsuitable for individual screening, academic decisions, or claims about Filipino university students.

**Dataset attribution.** Ovi Sarker and BM Sabbir Hossen Riad (2025), [extended dataset](https://doi.org/10.5281/zenodo.17389336), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived from Syeed et al. (2024), [original dataset](https://doi.org/10.6084/m9.figshare.25771164.v1). MindCheck standardizes selected labels and removes empty and duplicate rows in its derived copy.
""")
