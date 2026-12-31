import sqlite3

import pytest


@pytest.fixture
def restaurant_id(db):
    """A saved restaurant for visits to link to."""
    return db.execute("INSERT INTO restaurants (name) VALUES ('Test Cafe')").lastrowid


def insert_visit(db, restaurant_id, visited_on="2026-12-01", would_go_back="yes"):
    db.execute(
        "INSERT INTO visits (restaurant_id, visited_on, would_go_back) VALUES (?, ?, ?)",
        (restaurant_id, visited_on, would_go_back),
    )


@pytest.mark.parametrize("answer", ["definitely", "yes", "no"])
def test_allowed_would_go_back_answers(db, restaurant_id, answer):
    insert_visit(db, restaurant_id, would_go_back=answer)
    assert db.execute("SELECT would_go_back FROM visits").fetchone()[0] == answer


@pytest.mark.parametrize("answer", ["maybe", "Yes", "", None])
def test_other_would_go_back_answers_are_rejected(db, restaurant_id, answer):
    with pytest.raises(sqlite3.IntegrityError):
        insert_visit(db, restaurant_id, would_go_back=answer)


@pytest.mark.parametrize("date", ["2026-02-30", "12/01/2026", "yesterday", "", None])
def test_invalid_dates_are_rejected(db, restaurant_id, date):
    with pytest.raises(sqlite3.IntegrityError):
        insert_visit(db, restaurant_id, visited_on=date)


def test_visit_to_unknown_restaurant_is_rejected(db):
    with pytest.raises(sqlite3.IntegrityError):
        insert_visit(db, restaurant_id=999)


def test_restaurant_can_have_several_visits(db, restaurant_id):
    insert_visit(db, restaurant_id, visited_on="2026-11-01", would_go_back="no")
    insert_visit(db, restaurant_id, visited_on="2026-12-01", would_go_back="definitely")
    assert db.execute("SELECT count(*) FROM visits").fetchone()[0] == 2


def test_restaurant_with_visits_cannot_be_deleted(db, restaurant_id):
    insert_visit(db, restaurant_id)
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("DELETE FROM restaurants WHERE id = ?", (restaurant_id,))
