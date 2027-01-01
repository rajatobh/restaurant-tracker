"""Log a visit to a saved restaurant."""

from contextlib import closing

import streamlit as st

from restaurant_tracker.database import connect
from restaurant_tracker.formatting import escape_markdown, label_restaurants
from restaurant_tracker.forms import clean_text
from restaurant_tracker.restaurants import list_restaurants
from restaurant_tracker.visits import add_visit


def show_add_form(db, restaurants):
    labels = label_restaurants(restaurants)

    # A new key after each save gives us a new, empty form
    form_number = st.session_state.setdefault("visit_form_number", 0)
    with st.form(f"add_visit_{form_number}"):
        restaurant_id = st.selectbox(
            "Restaurant",
            list(labels),
            index=None,
            format_func=labels.get,
            placeholder="Choose a restaurant",
        )
        visited_on = st.date_input("Date", max_value="today", format="MM/DD/YYYY")
        would_go_back = st.segmented_control(
            "Would you go back?",
            ["definitely", "yes", "no"],
            format_func=str.capitalize,
        )
        mood = st.text_input("Mood", placeholder="e.g. cozy, good for a date")
        good = st.text_area("The good")
        bad = st.text_area("The bad")
        submitted = st.form_submit_button("Save visit", type="primary")

    if not submitted:
        return
    if restaurant_id is None:
        st.error("Please choose a restaurant.")
        return
    if would_go_back is None:
        st.error("Please say whether you'd go back.")
        return

    add_visit(
        db,
        restaurant_id,
        visited_on.isoformat(),
        would_go_back,
        mood=clean_text(mood),
        good=clean_text(good),
        bad=clean_text(bad),
    )
    st.session_state["visit_form_number"] += 1
    st.session_state["visit_message"] = f"Saved your visit to {labels[restaurant_id]}."
    st.rerun()


st.title("Add a visit")

if message := st.session_state.pop("visit_message", None):
    st.success(escape_markdown(message))

with closing(connect()) as db:
    restaurants = list_restaurants(db)
    if restaurants:
        show_add_form(db, restaurants)
    else:
        st.info("Add a restaurant first, then you can log a visit to it.")

st.page_link("app_pages/restaurants.py", label="Not in the list? Add a restaurant")
