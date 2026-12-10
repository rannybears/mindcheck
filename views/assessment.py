"""In-session voluntary screening and immediate PHQ-9 item-nine guidance."""
import streamlit as st

from utils.instruments import CMU, ITEMS, OPTIONS, PFIZER_TERMS, PROMPT, SOURCES
from utils.recommendation_engine import SUPPORT, recommendations
from utils.scoring import LIMITS, interpretation, needs_immediate_support, score

def render():
    st.title("Mental wellness assessment")
    st.write("Participation is voluntary. You can leave at any time. Answers stay in this session and are never written to disk.")
    instrument = st.selectbox("Choose an assessment", ["GAD-7", "PHQ-9", "PSS-10"],
                              format_func={"PSS-10": "PSS-10 ? Perceived stress", "GAD-7": "GAD-7 ? Anxiety symptoms",
                                           "PHQ-9": "PHQ-9 ? Depressive symptoms"}.get)
    if instrument == "PSS-10":
        st.info("The interactive PSS-10 is unavailable while permission to reproduce the questionnaire is unconfirmed. "
                "The verified scoring method is used for the dataset audit.")
        st.link_button("PSS-10 information from Carnegie Mellon", CMU)
        return

    state = st.session_state
    keys = [f"{instrument}_response_{i}" for i in range(len(ITEMS[instrument]))]
    def reset():
        for key in keys:
            state.pop(key, None)
        state.pop(f"{instrument}_difficulty", None)
        state.pop("assessment_submitted", None)

    st.button("Reset answers", on_click=reset)
    st.write(PROMPT)
    progress = st.empty()
    answers = []
    for i, (item, key) in enumerate(zip(ITEMS[instrument], keys), 1):
        answer = st.radio(f"{i}. {item}", range(4), format_func=OPTIONS.__getitem__,
                          index=None, horizontal=True, key=key)
        answers.append(answer)
        if i == 9 and needs_immediate_support(instrument, answer):
            st.warning(SUPPORT)
            st.page_link("views/support.py", label="Open support resources")
    completed = sum(answer is not None for answer in answers)
    progress.progress(completed / len(keys), text=f"{completed} of {len(keys)} answered")
    if any(answer for answer in answers):
        st.radio("If you checked off any problems, how difficult have these problems made it for you to do "
                 "your work, take care of things at home, or get along with other people?",
                 ["Not difficult at all", "Somewhat difficult", "Very difficult", "Extremely difficult"],
                 index=None, key=f"{instrument}_difficulty", help="Optional. This response does not affect the total.")
    if st.button("Show my score", type="primary"):
        if completed < len(keys):
            st.error("Please answer all items before viewing your score.")
        else:
            state["assessment_submitted"] = (instrument, tuple(answers))
    if state.get("assessment_submitted") == (instrument, tuple(answers)):
        total = score(instrument, answers)
        count, maximum = LIMITS[instrument]
        st.subheader("Your screening score")
        st.metric("Total", f"{total} / {count * maximum}")
        st.write(f"Symptom range: {interpretation(instrument, total)}. A screening score cannot establish a diagnosis.")
        for suggestion in recommendations(instrument, total):
            st.markdown(f"- {suggestion}")
        st.page_link("views/support.py", label="Find professional support")
    st.caption("Developed by Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and colleagues with an educational grant from Pfizer.")
    st.markdown(f"[Instrument source]({SOURCES[instrument]}) ? [Pfizer use terms]({PFIZER_TERMS})")

render()
