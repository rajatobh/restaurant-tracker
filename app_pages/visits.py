"""The home page: every visit, newest first."""

from contextlib import closing

import streamlit as st

from restaurant_tracker.database import connect
from restaurant_tracker.formatting import describe_restaurant, escape_markdown
from restaurant_tracker.visits import list_visits


def show_visit(visit):
    with st.container(border=True):
        st.subheader(escape_markdown(visit["name"]))
        st.caption(escape_markdown(describe_restaurant(visit)))
        st.text(f"Visited: {visit['visited_on']}")
        st.text(f"Would go back: {visit['would_go_back']}")
        for label, column in [("Mood", "mood"), ("Good", "good"), ("Bad", "bad")]:
            if visit[column]:
                st.text(f"{label}: {visit[column]}")


st.title("My visits")

# closing() closes the database when the page is done, even after an error
with closing(connect()) as db:
    visits = list_visits(db)

if not visits:
    st.info("No visits yet.")

for visit in visits:
    show_visit(visit)
