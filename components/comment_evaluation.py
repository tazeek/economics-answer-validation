import streamlit as st

def _index(options: list, value):

    try:
        return options.index(value)
    except ValueError:
        return None

def render_fidelity(fidelity_saved, essay_id):

    naturalness = None
    consistency = None
    
    with st.expander("Essay Fidelity Assessment", expanded=True):
        
        # Q1: Overall Naturalness
        naturalness_options = [
            "Very unnatural",
            "Somewhat unnatural",
            "Neither natural nor unnatural",
            "Somewhat natural",
            "Very natural"
        ]
        
        naturalness = st.radio(
            "How natural does this essay read as a response written by a real student?",
            naturalness_options,
            key=f"overall_naturalness_{essay_id}",
            index=_index(naturalness_options, fidelity_saved.get("overall_naturalness")),
            horizontal=True
        )

        # Q2: Writing Consistency
        consistency_options = [
            "Very inconsistent",
            "Somewhat inconsistent",
            "Neither consistent nor inconsistent",
            "Somewhat consistent",
            "Very consistent"
        ]

        consistency = st.radio(
            "How consistent is the writing style throughout the essay?",
            consistency_options,
            key=f"writing_consistency_{essay_id}",
            index=_index(consistency_options, fidelity_saved.get("writing_consistency")),
            horizontal=True
        )

    # Return annotations
    return {
        "overall_naturalness": naturalness,
        "writing_consistency": consistency
    }

def render_rubric(essay_id, rubric, saved_rubric):

    saved_rubric = saved_rubric or {}
    criterias = rubric['criteria']

    results = {}

    with st.expander("Rubric Answering", expanded=True):

        for criteria in criterias:

            criteria_id = criteria['criteria_id']
            current_answer = saved_rubric.get(criteria_id, None)

            maximum_marks = criteria['maximum_marks_allowed']
            possible_marks = list(range(0, maximum_marks + 1))

            # Display the criteria
            marks_given = st.radio(
                f"{criteria['criteria']} (Maximum marks: {criteria['maximum_marks_allowed']})",
                possible_marks,
                index=_index(possible_marks, current_answer),
                key=f"marks_{essay_id}_{criteria_id}",
                horizontal=True,
            )

            # Add to the array
            results[criteria_id] = marks_given

    return results

