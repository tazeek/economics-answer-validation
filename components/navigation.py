import streamlit as st


def render_navigation(essays: list[dict], annotations: dict, current_index: int) -> int:
    
    """Render a searchable, compact comment selector with completion indicators."""

    # For the searchbar
    st.subheader("Select a comment")

    # Show completion status for every comment.
    options = [
        f"{'✅' if annotations.get(essay['essay_id'], {}).get('completed') else '🟡'}  "
        f"{essay['essay_id']}"
        for essay in essays
    ]

    selected_pos = st.selectbox(
        "✅ complete · 🟡 incomplete",
        options=range(len(essays)),
        format_func=lambda pos: options[pos],
        index=current_index,
    )

    return selected_pos
