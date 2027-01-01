import sqlite3

import pytest

from restaurant_tracker.database import connect


def test_restaurant_can_be_stored_and_read_by_column_name(db):
    db.execute("INSERT INTO restaurants (name, price) VALUES ('Test Cafe', 2)")
    row = db.execute("SELECT * FROM restaurants").fetchone()
    assert row["name"] == "Test Cafe"
    assert row["price"] == 2


def test_price_can_be_left_empty(db):
    db.execute("INSERT INTO restaurants (name) VALUES ('Test Cafe')")
    assert db.execute("SELECT price FROM restaurants").fetchone()["price"] is None


@pytest.mark.parametrize("price", [0, 5, 2.5, "cheap"])
def test_invalid_price_is_rejected(db, price):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            "INSERT INTO restaurants (name, price) VALUES ('Test Cafe', ?)", (price,)
        )


@pytest.mark.parametrize("name", [None, "", "   "])
def test_name_is_required(db, name):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO restaurants (name) VALUES (?)", (name,))


def test_links_between_tables_are_enforced(db):
    assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_reopening_the_database_keeps_the_data(tmp_path):
    path = tmp_path / "new_folder" / "test.db"

    first = connect(path)
    first.execute("INSERT INTO restaurants (name) VALUES ('Test Cafe')")
    first.commit()
    first.close()

    second = connect(path)
    assert second.execute("SELECT name FROM restaurants").fetchone()["name"] == "Test Cafe"
    second.close()


def test_database_path_setting_is_used(tmp_path, monkeypatch):
    path = tmp_path / "from_setting.db"
    monkeypatch.setenv("DATABASE_PATH", str(path))
    connect().close()
    assert path.exists()
