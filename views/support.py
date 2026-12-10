"""Verified Philippine support directories and emergency guidance."""
import streamlit as st

st.title("Support resources")
st.warning("If you may be in immediate danger, contact local emergency services or go to the nearest emergency department. If possible, ask someone you trust to stay with you or help you get there.")
with st.container(border=True):
    st.subheader("Start with your campus")
    st.write("Ask your university guidance office or student affairs team how to make a confidential counseling appointment.")
    st.write("You can also ask a trusted friend, family member, instructor, or adviser to help you make the first contact.")
with st.container(border=True):
    st.subheader("Find professional help in the Philippines")
    st.write("A licensed mental health professional can help you talk through symptoms, how they affect daily life, and available support.")
    st.link_button("CHED mental health support directory", "https://region1.ched.gov.ph/page/mentalhealth")
    st.link_button("DOH guidance on seeking professional support", "https://caro.doh.gov.ph/consult-a-professional-at-the-first-sign-of-mental-health-symptoms/")
