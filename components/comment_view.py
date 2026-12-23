import json
import streamlit as st

def render_essay(essay, question) -> list[dict]:

    st.markdown(f"### ID: `{essay['essay_id']}`")

    st.markdown(f"**Question**: {question['prompt']}")

    st.markdown("**Answered Essay:**")
    st.info(essay['essay'])

    return None
