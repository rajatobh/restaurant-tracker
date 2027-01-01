"""Runs the real app without a browser, using a temporary database."""

from contextlib import closing

import pytest
from streamlit.testing.v1 import AppTest

from restaurant_tracker.database import connect
from restaurant_tracker.restaurants import add_restaurant
from restaurant_tracker.visits import add_visit


@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):
    """Point the app at an empty database for every test in this file."""
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))


def open_app():
    app = AppTest.from_file("../app.py").run()
    assert not app.exception
    return app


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
