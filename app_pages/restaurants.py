"""Add restaurants and see the ones already saved."""

from contextlib import closing

import streamlit as st

from restaurant_tracker.database import connect
from restaurant_tracker.formatting import describe_restaurant, escape_markdown
from restaurant_tracker.forms import clean_text, reuse_spelling
from restaurant_tracker.restaurants import add_restaurant, list_restaurants


def values_in_use(restaurants, column):
    """Every different value saved in a column, A to Z, to offer in a dropdown."""
    values = {restaurant[column] for restaurant in restaurants if restaurant[column]}
    return sorted(values, key=str.casefold)


def show_add_form(db, restaurants):
    cuisines = values_in_use(restaurants, "cuisine")
    types = values_in_use(restaurants, "type")

    # Changing the key after a save gives us a new, empty form. After a mistake
    # the key stays the same, so nothing typed is lost.
    form_number = st.session_state.setdefault("restaurant_form_number", 0)
    with st.form(f"add_restaurant_{form_number}"):
        name = st.text_input("Name")
        cuisine = st.selectbox(
            "Cuisine",
            cuisines,
            index=None,
            placeholder="Choose one or type a new one",
            accept_new_options=True,
        )
        type = st.selectbox(
            "Type",
            types,
            index=None,
            placeholder="Choose one or type a new one, e.g. cafe",
            accept_new_options=True,
        )
        price = st.segmented_control(
            "Price", [1, 2, 3, 4], format_func=lambda level: r"\$" * level
        )
        city = st.text_input("City")
        submitted = st.form_submit_button("Add restaurant", type="primary")

    if not submitted:
        return
    if not clean_text(name):
        st.error("Please enter a name.")
        return

    add_restaurant(
        db,
        clean_text(name),
        cuisine=reuse_spelling(cuisine, cuisines),
        type=reuse_spelling(type, types),
        price=price,
        city=clean_text(city),
    )
    st.session_state["restaurant_form_number"] += 1
    st.session_state["restaurant_message"] = f"Added {clean_text(name)}."
    st.rerun()


st.title("Restaurants")

# A message saved just before a rerun is shown once, then removed
if message := st.session_state.pop("restaurant_message", None):
    st.success(escape_markdown(message))

with closing(connect()) as db:
    restaurants = list_restaurants(db)
    show_add_form(db, restaurants)

st.header("Saved restaurants")
if not restaurants:
    st.info("No restaurants yet.")
for restaurant in restaurants:
    with st.container(border=True):
        st.markdown(f"**{escape_markdown(restaurant['name'])}**")
        st.caption(escape_markdown(describe_restaurant(restaurant)))
