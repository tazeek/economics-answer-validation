from pathlib import Path
import json

import pandas as pd
import streamlit as st

REQUIRED_COLUMNS = [
    "comment_id", "comment_text", "parent_text", "llm_emotion",
    "llm_stance", "llm_relation", "llm_pairs",
]


def authenticate(user_id: str, password: str) -> bool:

    if user_id not in st.secrets:
        return False

    real_password = st.secrets[user_id]['password']

    if real_password != password:
        return False

    return True

def load_files():

    essays_output_file = "files/essay_output"
    essay_questions_file = "files/question_list"
    essay_rubrics_file = "files/rubrics"

    # Load the essays
    all_essays = []
    with open(f'{essays_output_file}.json', "r", encoding="utf-8") as f:
        all_essays = json.load(f)

    # Load the questions
    all_questions = []
    with open(f'{essay_questions_file}.json', "r", encoding="utf-8") as f:
        all_questions = json.load(f)

    # Load the rubrics
    all_rubric = []
    with open(f'{essay_rubrics_file}.json', "r", encoding="utf-8") as f:
        all_rubric = json.load(f)

    return all_essays, all_questions, all_rubric
