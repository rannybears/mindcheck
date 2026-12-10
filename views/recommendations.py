import streamlit as st

from utils.recommendation_engine import WELLNESS

st.title("Wellness recommendations")
st.write("Choose a small step that fits your routine. If distress persists or affects daily life, consider speaking with a qualified professional.")
for title, tip in WELLNESS.items():
    with st.container(border=True):
        st.subheader(title)
        st.write(tip)
st.page_link("views/support.py", label="Find counseling and support")
st.link_button("Read more about self-care", "https://www.nimh.nih.gov/health/topics/caring-for-your-mental-health")
