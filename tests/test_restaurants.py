import sqlite3

import pytest

from restaurant_tracker.database import connect
from restaurant_tracker.restaurants import (
    add_restaurant,
    get_restaurant,
    list_restaurants,
)


def test_added_restaurant_can_be_read_back(db):
    new_id = add_restaurant(
        db, "Test Cafe", cuisine="Thai", type="cafe", price=2, city="Davis"
    )
    assert dict(get_restaurant(db, new_id)) == {
        "id": new_id,
        "name": "Test Cafe",
        "cuisine": "Thai",
        "type": "cafe",
        "price": 2,
        "city": "Davis",
    }


def test_only_the_name_is_required(db):
    new_id = add_restaurant(db, "Test Cafe")
    assert get_restaurant(db, new_id)["cuisine"] is None


def test_unknown_id_returns_none(db):
    assert get_restaurant(db, 999) is None


def test_list_is_empty_at_first(db):
    assert list_restaurants(db) == []


def test_list_is_alphabetical_ignoring_case(db):
    for name in ["Zed's", "apple Diner", "Bistro"]:
        add_restaurant(db, name)
    assert [r["name"] for r in list_restaurants(db)] == ["apple Diner", "Bistro", "Zed's"]


def test_sql_in_a_name_is_saved_as_plain_text(db):
    name = "Bob's'); DROP TABLE restaurants; --"
    add_restaurant(db, name)
    assert [r["name"] for r in list_restaurants(db)] == [name]


def test_invalid_restaurant_is_not_saved(db):
    with pytest.raises(sqlite3.IntegrityError):
        add_restaurant(db, "Test Cafe", price=9)
    assert list_restaurants(db) == []


def test_saved_restaurant_is_there_after_reopening(tmp_path):
    path = tmp_path / "test.db"
    first = connect(path)
    add_restaurant(first, "Test Cafe")
    first.close()

    second = connect(path)
    assert len(list_restaurants(second)) == 1
    second.close()
