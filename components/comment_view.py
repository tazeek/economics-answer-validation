import json
import streamlit as st

def parent_text_dilemma(comment):

    parent_text_nan = isinstance(comment.get('parent_text'), float)
    parent_id_nan = isinstance(comment.get('parent_id'), float)

    if (parent_text_nan) and (parent_id_nan):
        return "[None]"                          

    # Check: If parent_id exists but there is no parent_text
    if (not parent_id_nan) and (parent_text_nan):
        return '[Deleted|Removed]'

    return comment.get('parent_text')


def render_essay(essay, question) -> list[dict]:

    st.markdown(f"### ID: `{essay['essay_id']}`")

    st.markdown("**Question**")
    st.info(f"{question['prompt']}")

    st.markdown("**Answered Essay:**")
    st.info(essay['essay'])

    return None
