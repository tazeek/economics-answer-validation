import uuid
from datetime import datetime, timezone
from streamlit_scroll_to_top import scroll_to_here

import streamlit as st

from components.comment_evaluation import render_rubric, render_fidelity
from components.comment_view import render_essay
from components.navigation import render_navigation
from components.pair_evaluation import render_pair_validation
from services.annotation_service import (
    build_final_submission, completed_count, get_essay_annotation, is_comment_complete,
)
from services.database import (
    finalize_submission, get_final_submission, load_progress, save_progress, update_email_status,
)
from services.email_service import send_submission_email
from utils.config import authenticate, load_files

from pprint import pprint

st.set_page_config(page_title="Social Media AI-Ad Annotation", page_icon="🗂️", layout="wide")

if "scroll_to_top" in st.session_state:
    scroll_to_here(0, key="top_anchor")  # 0 ms delay
    st.session_state.scroll_to_top = False  # Reset state

def find_next_incomplete(essays, annotations, current_index):

    for idx, essays in enumerate(essays):
        essay_id = essays["essay_id"]
        state = annotations.get(essay_id, {})

        if not state.get("completed", False):
            return idx

    # All comments are completed so we stay on the current page
    return current_index

def init_state():
    defaults = {"active_annotator": None, "progress": None, "current_index": 0, "login_error": ""}

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def login_screen():
    st.title("Social Media Comment Annotation")
    st.markdown("## Welcome Back!")

    st.markdown("""
    Thank you for participating in this annotation exercise again.

    In this round, you will review comments from social media platforms. Each comment has been labelled with the following:

    - **Overall emotion:** The emotion conveyed by the comment as a whole.
    - **AI stance:** The comment's stance toward AI-generated advertising.
    - **Relation to parent comment:** How the comment relates to its parent comment, if one is provided.
    - **Aspect-emotion pairs:** The aspects discussed in the comment and the emotions associated with each aspect.

    We would appreciate your help in evaluating these labels based on your own interpretation of each comment. There are no right or wrong answers in terms of personal opinion; we are interested in your independent assessment of whether the labels accurately represent the comments.

    Thank you for your time and contribution!
    """)

    comments = None

    with st.form("login_form"):
        st.write("Sign in with the annotator ID and password provided")
        user_id = st.text_input("Annotator ID", autocomplete="username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)

    if submitted:
        if authenticate(user_id.strip(), password):

            try:
                progress = load_progress(user_id.strip())
            except Exception as exc:
                st.error(f"Could not connect to the annotation database: {exc}")
                return
            
            st.session_state.active_annotator = user_id.strip()
            st.session_state.progress = progress

            st.rerun()
        else:
            st.error("The annotator ID or password is incorrect.")

    return comments


def persist_current(show_success: bool = False):

    # For saving progress
    user_id = st.session_state.active_annotator
    progress = st.session_state.progress

    if not user_id or not progress or progress.get("status") == "completed":
        return
    
    save_progress(user_id, progress)

    if show_success:
        st.success("Progress saved to the database.")


def attempt_email(final_json: dict):
    user_id = st.session_state.active_annotator

    try:
        send_submission_email(user_id, final_json["submission_reference"], final_json)
        update_email_status(user_id, "sent")

        st.session_state.progress["email_status"] = "sent"
        st.success("Final JSON emailed to the researcher.")

    except Exception as exc:

        update_email_status(user_id, "failed")
        st.session_state.progress["email_status"] = "failed"
        st.error(f"The submission is safely stored in MongoDB, but the email could not be confirmed: {exc}")


def submit_all(essays):
    user_id = st.session_state.active_annotator
    progress = st.session_state.progress

    # Check if completed
    count = completed_count(essays, progress["annotations"])

    if count != len(essays):
        st.error(f"Please complete all comments before submitting. Completed: {count}/{len(essays)}.")
        return

    # Prepare the final submission
    final_json = build_final_submission(
        user_id=user_id, comments=essays, annotations=progress["annotations"],
        submission_reference=str(uuid.uuid4()), submitted_at=datetime.now(timezone.utc).isoformat(),
    )

    # Send the submission
    try:
        saved = finalize_submission(user_id, final_json)
    except Exception as exc:
        st.error(f"Could not save the final submission: {exc}")
        return
    
    st.session_state.progress = saved
    snapshot = saved.get("final_submission")

    if not snapshot:
        st.error("The finalized JSON snapshot is missing from the database record.")
        return

    # Send the email
    if saved.get("email_status") != "sent":
        attempt_email(snapshot)

    st.rerun()


def retry_email():
    user_id = st.session_state.active_annotator
    snapshot = get_final_submission(user_id)
    if not snapshot:
        st.error("No finalized submission was found to email.")
        return
    attempt_email(snapshot)
    st.rerun()


def render_completed():

    progress = st.session_state.progress
    st.title("Submission completed")
    st.success("Your final annotation snapshot is stored in the database.")

    snapshot = progress.get("final_submission") or {}
    st.write(f"Submission reference: `{snapshot.get('submission_reference', 'Unavailable')}`")
    st.write(f"Email status: **{progress.get('email_status', 'unknown')}**")

    if progress.get("email_status") == "failed":
        if st.button("Retry email to researcher", type="primary"):
            retry_email()
    
    st.info("This account's submission is locked after final submission. Contact the researcher if a correction is needed.")
    if st.button("Sign out"):
        st.session_state.active_annotator = None
        st.session_state.progress = None
        st.session_state.current_index = 0
        st.rerun()

def essay_helper(questions, id):

    for question in questions:
        if question['question_id'] == id:
            return question

    return None


def render_app(essays, questions, rubric):

    # Load the progress
    user_id = st.session_state.active_annotator
    progress = st.session_state.progress

    if progress.get("status") == "completed":
        render_completed()
        return

    # Load the annotations and display
    annotations = progress.setdefault("annotations", {})
    total = len(essays)
    done = completed_count(essays, annotations)

    st.title("EconsEssay: Essay Validation")
    st.markdown(f"Signed in as `{user_id}`")
    st.progress(done / total, text=f"Completed {done} of {total} essays")

    if st.button("Submit all annotations", type="primary", use_container_width=True):
        submit_all(essays)

    index = st.session_state.current_index

    # Sidebar
    # For the sidebar
    with st.sidebar:

        # Check if the dropdown has a new index selected
        possible_new_index = render_navigation(essays, annotations, index) 

        # Re-run if it is different
        # We also need to ensure that this new index is not overwritten
        if possible_new_index != index:
            st.session_state.current_index = possible_new_index
            st.session_state.can_ignore = True
            st.rerun()

        st.divider()

        # For signing out
        if st.button("Sign out", use_container_width=True):
            try:
                persist_current()
            except Exception as exc:
                st.error(f"Could not save progress before signing out: {exc}")
                return
            
            st.session_state.active_annotator = None
            st.session_state.progress = None
            st.session_state.current_index = 0
            st.rerun()

    # Get the current index of the previous session
    index = st.session_state.current_index
    essay = essays[index]

    essay_id = str(essay["essay_id"])
    question_id = essay['question_id']

    question_obj = essay_helper(questions, question_id)
    rubric_obj = essay_helper(rubric, question_id)

    # Prepare the display
    current_labels = get_essay_annotation(annotations, essay_id)
    predicted_pairs = render_essay(essay, question_obj)

    # Saved annotations
    rubric_saved = current_labels.get("rubric_answers", {})
    fidelity_saved = current_labels.get("fidelity_information", {})

    # Create the annotation options
    with st.form(f"annotation_form_{essay_id}"):

        # Part I: the rubric
        rubric_stage = render_rubric(essay_id, rubric_obj, rubric_saved)

        st.divider()

        # Part II: the fidelity test
        fidelity_stage = render_fidelity(fidelity_saved)

        # Save once all done
        save_clicked = st.form_submit_button("Save comment", type="primary", use_container_width=True)

        if save_clicked:

            candidate = {
                "rubric_answers": rubric_stage,
                "fidelity_information": fidelity_stage,
                "completed": False,
                "last_saved_at": datetime.now(timezone.utc).isoformat()
            }

            # Check for completion
            incomplete = False

            if not is_comment_complete(candidate, predicted_pairs):
                st.error("This essay cannot be marked complete yet. Fill all required fields.")
                incomplete = True

            if not incomplete:

                candidate["completed"] = True

                # Save to database
                annotations[essay_id] = candidate
                progress["annotations"] = annotations
    
                try:
                    save_progress(user_id, progress)
                    st.session_state.progress = progress
                    st.success("Comment saved to MongoDB.")
    
                    next_index = find_next_incomplete(essays, annotations, st.session_state.current_index)
                    st.session_state.current_index = next_index
                    st.session_state.can_ignore = False
                    st.session_state.scroll_to_top = True
                    st.rerun()
    
                except Exception as exc:
                    st.error(f"Could not save this comment: {exc}")
            

    # Breakout point
    return


    if save_clicked:

        # Prepare the database storage
        candidate = {
            "stage_a": stage_a,
            "pairs": pair_results,
            "missing_pairs_feedback": missing_feedback,
            "completed": False,
            "last_saved_at": datetime.now(timezone.utc).isoformat(),
        }

        # Check for completion
        incomplete = False
        
        if not is_comment_complete(candidate, predicted_pairs):
            st.error("This comment cannot be marked complete yet. Fill all required fields.")
            incomplete = True

        if not incomplete:

            candidate["completed"] = True

            # Save to the database
            annotations[comment_id] = candidate
            progress["annotations"] = annotations

            try:
                save_progress(user_id, progress)
                st.session_state.progress = progress
                st.success("Comment saved to MongoDB.")

                next_index = find_next_incomplete(comments, annotations, st.session_state.current_index)
                st.session_state.current_index = next_index
                st.session_state.can_ignore = False
                st.session_state.scroll_to_top = True
                st.rerun()

            except Exception as exc:
                st.error(f"Could not save this comment: {exc}")


def main():

    init_state()

    if "scroll_to_top" not in st.session_state:
        st.session_state.scroll_to_top = False

    # Otherwise: Login
    if not st.session_state.active_annotator:
        login_screen()
        return

    # Load the files for global usage: essay, question, rubric
    essays, questions, rubric = load_files()

    # Get the next selected index
    if ('can_ignore' in st.session_state) and st.session_state.can_ignore:
        ...
    else:
        st.session_state.current_index = find_next_incomplete(essays,st.session_state.progress['annotations'],0)

    # Check for active annotator from the database
    # Load the progress from what was completed
    if st.session_state.get("active_annotator") != st.session_state.get("progress", {}).get("user_id"):
        st.session_state.progress = load_progress(st.session_state.active_annotator)

    # Create the app layout
    render_app(essays, questions, rubric)

if __name__ == "__main__":
    main()
