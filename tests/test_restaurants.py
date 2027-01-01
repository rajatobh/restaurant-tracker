import sqlite3

import pytest

from restaurant_tracker.database import connect
from restaurant_tracker.restaurants import (
    add_restaurant,
    delete_restaurant,
    get_restaurant,
    list_restaurants,
    update_restaurant,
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


def test_update_changes_only_the_chosen_restaurant(db):
    first = add_restaurant(db, "Test Cafe", cuisine="Thai", price=2)
    second = add_restaurant(db, "Other Cafe", cuisine="Thai", price=2)

    updated = update_restaurant(
        db, first, name="New Name", cuisine="Lao", type="cafe", price=3, city="Davis"
    )

    assert updated is True
    assert dict(get_restaurant(db, first)) == {
        "id": first,
        "name": "New Name",
        "cuisine": "Lao",
        "type": "cafe",
        "price": 3,
        "city": "Davis",
    }
    assert get_restaurant(db, second)["name"] == "Other Cafe"


def test_invalid_update_keeps_the_old_details(db):
    new_id = add_restaurant(db, "Test Cafe", price=2)
    with pytest.raises(sqlite3.IntegrityError):
        update_restaurant(
            db, new_id, name="New Name", cuisine=None, type=None, price=9, city=None
        )
    assert get_restaurant(db, new_id)["name"] == "Test Cafe"
    assert get_restaurant(db, new_id)["price"] == 2


def test_delete_removes_only_the_chosen_restaurant(db):
    first = add_restaurant(db, "Test Cafe")
    second = add_restaurant(db, "Other Cafe")
    assert delete_restaurant(db, first) is True
    assert [r["id"] for r in list_restaurants(db)] == [second]


def test_restaurant_with_visits_is_not_deleted(db):
    new_id = add_restaurant(db, "Test Cafe")
    db.execute(
        """
        INSERT INTO visits (restaurant_id, visited_on, would_go_back)
        VALUES (?, '2026-12-01', 'yes')
        """,
        (new_id,),
    )
    db.commit()

    with pytest.raises(sqlite3.IntegrityError):
        delete_restaurant(db, new_id)
    assert get_restaurant(db, new_id) is not None


def test_update_and_delete_report_an_unknown_id(db):
    assert delete_restaurant(db, 999) is False
    assert (
        update_restaurant(
            db, 999, name="Test Cafe", cuisine=None, type=None, price=None, city=None
        )
        is False
    )
