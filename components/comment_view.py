import json
import streamlit as st

def render_essay(essay, question) -> list[dict]:

    st.markdown(f"**Question**: {question['prompt']}")

    st.markdown("**Answered Essay:**")

    essay_display = essay['essay'].replace("$", r"\$")
    st.info(essay_display)

    return None
