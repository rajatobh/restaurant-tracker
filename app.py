"""Starts the app: streamlit run app.py"""

import streamlit as st

st.set_page_config(page_title="Restaurant Tracker", page_icon="🍜")

page = st.navigation(
    [
        st.Page("app_pages/visits.py", title="My visits", default=True),
        st.Page("app_pages/add_visit.py", title="Add a visit"),
        st.Page("app_pages/restaurants.py", title="Restaurants"),
    ]
)
page.run()
