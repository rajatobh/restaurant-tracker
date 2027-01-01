"""Runs the real app without a browser, using a temporary database."""

from contextlib import closing
from datetime import date

import pytest
from streamlit.testing.v1 import AppTest

from restaurant_tracker.database import connect
from restaurant_tracker.restaurants import add_restaurant, list_restaurants
from restaurant_tracker.visits import add_visit, list_visits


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


def saved_visits():
    with closing(connect()) as db:
        return [dict(row) for row in list_visits(db)]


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


def test_visit_form_needs_a_restaurant_first():
    app = open_app("add_visit")
    assert "Add a restaurant first" in app.info[0].value
    assert not app.selectbox


def test_visit_can_be_added_from_the_form():
    with closing(connect()) as db:
        add_restaurant(db, "Other Cafe")
        cafe = add_restaurant(db, "Test Cafe")

    app = open_app("add_visit")
    field(app.selectbox, "Restaurant").set_value(cafe)
    field(app.date_input, "Date").set_value(date(2026, 12, 1))
    field(app.segmented_control, "Would you go back?").set_value("definitely")
    field(app.text_input, "Mood").set_value(" cozy ")
    field(app.text_area, "The good").set_value("great noodles")
    app.button[0].click().run()

    assert not app.exception
    assert "Saved your visit to Test Cafe" in app.success[0].value
    assert field(app.text_area, "The good").value == ""
    [visit] = saved_visits()
    assert visit["restaurant_id"] == cafe
    assert visit["visited_on"] == "2026-12-01"
    assert visit["would_go_back"] == "definitely"
    assert (visit["mood"], visit["good"], visit["bad"]) == ("cozy", "great noodles", None)


def test_incomplete_visit_shows_an_error_and_keeps_the_notes():
    with closing(connect()) as db:
        cafe = add_restaurant(db, "Test Cafe")

    app = open_app("add_visit")
    field(app.text_area, "The good").set_value("great noodles")
    app.button[0].click().run()
    assert app.error[0].value == "Please choose a restaurant."

    field(app.selectbox, "Restaurant").set_value(cafe)
    app.button[0].click().run()
    assert app.error[0].value == "Please say whether you'd go back."

    assert field(app.text_area, "The good").value == "great noodles"
    assert saved_visits() == []
