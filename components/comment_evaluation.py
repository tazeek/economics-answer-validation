import streamlit as st

def _index(options: list, value):

    try:
        return options.index(value)
    except ValueError:
        return None

def render_rubric(essay_id, rubric, saved_rubric):

    st.markdown("## Rubric Answering")
    st.caption("Give marks where necessary if the essay fulfills the conditions or such")

    saved_rubric = saved_rubric or []
    criterias = rubric['criteria']

    results = []

    for idx, criteria in enumerate(criterias):

        old = saved_rubric[idx] if idx < len(saved_rubric) else {}

        criteria_id = criteria['criteria_id']

        maximum_marks = criteria['maximum_marks_allowed']
        possible_marks = list(range(0, maximum_marks + 1))

        # Display the criteria
        marks_given = st.radio(
            f"{criteria['criteria']} (Maximum marks: {criteria['maximum_marks_allowed']})",
            possible_marks,
            index=_index(possible_marks, old.get("marks_given")),
            key=f"marks_{essay_id}_{criteria_id}",
            horizontal=True,
        )

        # Add to the array
        results.append({
            "criteria_id": criteria_id,
            "marks_given": marks_given, 
        })
        

    return None

def blank(comment: dict, rubric_obj, rubric_saved: dict) -> dict:

    # Create the top
    st.markdown("## Stage A — Rubric Marking")

    rubric_saved = rubric_saved or {}
    options = ["Yes", "No", "Uncertain"]

    emotion_ok = st.radio(
        f"Is the overall emotion of this comment correctly labelled as **{comment.get('emotion') or 'not provided'}**?",
        options, key=f"emotion_ok_{comment['comment_id']}",
        index=_index(options, saved.get("emotion_verdict")), horizontal=True,
    )

    stance_ok = st.radio(
        f"Is the comment's stance toward AI-generated advertising correctly labelled as **{comment.get('stance_label') or 'not provided'}**?",
        options, key=f"stance_ok_{comment['comment_id']}",
        index=_index(options, saved.get("stance_verdict")), horizontal=True,
    )

    relation_ok = st.radio(
        f"Is the comment's relation to its parent comment correctly labelled as **{comment.get('relation_label') or 'not provided'}**?",
        options, key=f"relation_ok_{comment['comment_id']}",
        index=_index(options, saved.get("relation_verdict")), horizontal=True,
    )

    reasoning = st.text_area(
        "Brief reasoning / notes (if any)", value=saved.get("reasoning", ""),
        key=f"stage_a_reason_verdict_{comment['comment_id']}",
        placeholder="Explain the reason for any correction, uncertainty, or unusual case.",
    )

    return {
        "parent_comment": comment.get('parent_text'),
        "target_comment": comment.get('post_comment'),
        "emotion": comment.get('emotion'),
        "stance": comment.get('stance_label'),
        "relation_parent": comment.get('relation_label'),
        "comment_source": comment.get('source'),
        "emotion_verdict": emotion_ok, 
        "stance_verdict": stance_ok, 
        "relation_verdict": relation_ok, 
        "reasoning": reasoning.strip(),
    }


def _index(options: list, value):

    try:
        return options.index(value)
    except ValueError:
        return None
