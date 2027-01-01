import sqlite3

import pytest

from restaurant_tracker.restaurants import add_restaurant, update_restaurant
from restaurant_tracker.visits import add_visit, get_visit, list_visits


@pytest.fixture
def cafe(db):
    """The id of a saved restaurant to visit."""
    return add_restaurant(
        db, "Test Cafe", cuisine="Thai", type="cafe", price=2, city="Davis"
    )


def test_added_visit_comes_back_with_restaurant_details(db, cafe):
    # A second restaurant gives the link something to get wrong
    add_restaurant(db, "Other Cafe", cuisine="Greek")
    new_id = add_visit(
        db,
        cafe,
        "2026-12-01",
        "definitely",
        mood="cozy",
        good="great noodles",
        bad="slow service",
    )
    assert dict(get_visit(db, new_id)) == {
        "id": new_id,
        "restaurant_id": cafe,
        "visited_on": "2026-12-01",
        "mood": "cozy",
        "good": "great noodles",
        "bad": "slow service",
        "would_go_back": "definitely",
        "name": "Test Cafe",
        "cuisine": "Thai",
        "type": "cafe",
        "price": 2,
        "city": "Davis",
    }


def test_mood_and_notes_are_optional(db, cafe):
    visit = get_visit(db, add_visit(db, cafe, "2026-12-01", "yes"))
    assert (visit["mood"], visit["good"], visit["bad"]) == (None, None, None)


def test_unknown_id_returns_none(db):
    assert get_visit(db, 999) is None


def test_visits_are_listed_newest_first(db, cafe):
    for date in ["2026-11-15", "2026-12-01", "2025-12-31"]:
        add_visit(db, cafe, date, "yes")
    dates = [visit["visited_on"] for visit in list_visits(db)]
    assert dates == ["2026-12-01", "2026-11-15", "2025-12-31"]


def test_restaurant_without_visits_is_not_listed(db, cafe):
    assert list_visits(db) == []


def test_editing_a_restaurant_updates_all_its_visits(db, cafe):
    add_visit(db, cafe, "2026-11-01", "yes")
    add_visit(db, cafe, "2026-12-01", "no")
    update_restaurant(
        db, cafe, name="New Name", cuisine="Thai", type="cafe", price=2, city="Davis"
    )
    assert [visit["name"] for visit in list_visits(db)] == ["New Name", "New Name"]


def test_invalid_visit_is_not_saved(db, cafe):
    with pytest.raises(sqlite3.IntegrityError):
        add_visit(db, cafe, "2026-12-01", "maybe")
    assert list_visits(db) == []
