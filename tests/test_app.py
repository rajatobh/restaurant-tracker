"""Runs the real app without a browser, using a temporary database."""

from contextlib import closing

import pytest
from streamlit.testing.v1 import AppTest

from restaurant_tracker.database import connect
from restaurant_tracker.restaurants import add_restaurant, list_restaurants
from restaurant_tracker.visits import add_visit


@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):
    """Point the app at an empty database for every test in this file."""
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))


def open_app(page="visits"):
    app = AppTest.from_file("../app.py").run()
    app.switch_page(f"app_pages/{page}.py").run()
    assert not app.exception
    return app


def field(widgets, label):
    """Find a form field by its label."""
    return next(widget for widget in widgets if widget.label == label)


def type_new_option(selectbox, text):
    """Type an entry that isn't in the dropdown yet.

    AppTest only accepts values already in the list, so we add it there first.
    """
    selectbox.options.append(text)
    selectbox.set_value(text)


def saved_restaurants():
    with closing(connect()) as db:
        return [dict(row) for row in list_restaurants(db)]


def test_visits_page_says_when_there_are_no_visits():
    assert open_app().info[0].value == "No visits yet."


def test_visits_page_shows_saved_visits_newest_first():
    with closing(connect()) as db:
        cafe = add_restaurant(db, "Test Cafe", cuisine="Thai", price=2)
        diner = add_restaurant(db, "Test Diner")
        add_visit(db, cafe, "2026-11-01", "no", bad="cold food")
        add_visit(db, diner, "2026-12-01", "definitely", good="pie for $5 or $6")

    app = open_app()

    assert [heading.value for heading in app.subheader] == ["Test Diner", "Test Cafe"]
    shown = [text.value for text in app.text]
    assert "Good: pie for $5 or $6" in shown
    assert "Bad: cold food" in shown
    assert not app.info


def test_restaurant_can_be_added_from_the_form():
    app = open_app("restaurants")
    field(app.text_input, "Name").set_value("  Test Cafe ")
    type_new_option(field(app.selectbox, "Cuisine"), "Thai")
    field(app.segmented_control, "Price").set_value(2)
    app.button[0].click().run()

    assert not app.exception
    assert app.success[0].value == r"Added Test Cafe\."
    assert saved_restaurants() == [
        {
            "id": 1,
            "name": "Test Cafe",
            "cuisine": "Thai",
            "type": None,
            "price": 2,
            "city": None,
        }
    ]
    assert field(app.text_input, "Name").value == ""


def test_missing_name_shows_an_error_and_keeps_the_rest():
    app = open_app("restaurants")
    field(app.text_input, "City").set_value("Davis")
    app.button[0].click().run()

    assert app.error[0].value == "Please enter a name."
    assert field(app.text_input, "City").value == "Davis"
    assert saved_restaurants() == []


def test_cuisine_reuses_the_spelling_already_saved():
    with closing(connect()) as db:
        add_restaurant(db, "First", cuisine="Thai")

    app = open_app("restaurants")
    field(app.text_input, "Name").set_value("Second")
    type_new_option(field(app.selectbox, "Cuisine"), "thai")
    app.button[0].click().run()

    assert [row["cuisine"] for row in saved_restaurants()] == ["Thai", "Thai"]
