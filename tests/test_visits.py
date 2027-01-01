import sqlite3

import pytest

from restaurant_tracker.restaurants import (
    add_restaurant,
    delete_restaurant,
    get_restaurant,
    update_restaurant,
)
from restaurant_tracker.visits import (
    add_visit,
    delete_visit,
    get_visit,
    list_visits,
    update_visit,
)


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


def test_update_changes_only_the_chosen_visit(db, cafe):
    other_cafe = add_restaurant(db, "Other Cafe")
    first = add_visit(db, cafe, "2026-11-01", "yes", good="noodles")
    second = add_visit(db, cafe, "2026-12-01", "yes", good="curry")

    updated = update_visit(
        db,
        first,
        restaurant_id=other_cafe,
        visited_on="2026-11-02",
        would_go_back="no",
        mood="loud",
        good="music",
        bad="cold food",
    )

    assert updated is True
    visit = get_visit(db, first)
    assert visit["name"] == "Other Cafe"
    assert visit["visited_on"] == "2026-11-02"
    assert visit["would_go_back"] == "no"
    assert (visit["mood"], visit["good"], visit["bad"]) == ("loud", "music", "cold food")
    assert get_visit(db, second)["good"] == "curry"


def test_invalid_update_keeps_the_old_visit(db, cafe):
    visit_id = add_visit(db, cafe, "2026-12-01", "yes", good="noodles")
    with pytest.raises(sqlite3.IntegrityError):
        update_visit(
            db,
            visit_id,
            restaurant_id=cafe,
            visited_on="2026-12-01",
            would_go_back="maybe",
            mood=None,
            good="changed",
            bad=None,
        )
    assert get_visit(db, visit_id)["good"] == "noodles"


def test_delete_removes_only_the_chosen_visit(db, cafe):
    first = add_visit(db, cafe, "2026-11-01", "yes")
    second = add_visit(db, cafe, "2026-12-01", "yes")
    assert delete_visit(db, first) is True
    assert [visit["id"] for visit in list_visits(db)] == [second]
    assert get_restaurant(db, cafe) is not None


def test_restaurant_can_be_deleted_once_its_visits_are_gone(db, cafe):
    visit_id = add_visit(db, cafe, "2026-12-01", "yes")
    delete_visit(db, visit_id)
    assert delete_restaurant(db, cafe) is True


def test_update_and_delete_report_an_unknown_id(db, cafe):
    assert delete_visit(db, 999) is False
    assert (
        update_visit(
            db,
            999,
            restaurant_id=cafe,
            visited_on="2026-12-01",
            would_go_back="yes",
            mood=None,
            good=None,
            bad=None,
        )
        is False
    )
