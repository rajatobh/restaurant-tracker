"""Opens the SQLite database and creates its tables."""

import os
import sqlite3
from pathlib import Path

DEFAULT_PATH = Path(__file__).parent.parent / "data" / "restaurants.db"

CREATE_RESTAURANTS = """
CREATE TABLE IF NOT EXISTS restaurants (
    id      INTEGER PRIMARY KEY,
    name    TEXT NOT NULL CHECK (trim(name) != ''),
    cuisine TEXT,
    type    TEXT,
    price   INTEGER CHECK (price IN (1, 2, 3, 4)),
    city    TEXT
)
"""

CREATE_VISITS = """
CREATE TABLE IF NOT EXISTS visits (
    id            INTEGER PRIMARY KEY,
    restaurant_id INTEGER NOT NULL REFERENCES restaurants (id),
    -- date() returns something different for impossible dates like 2026-02-30
    visited_on    TEXT NOT NULL CHECK (visited_on IS date(visited_on)),
    mood          TEXT,
    good          TEXT,
    bad           TEXT,
    would_go_back TEXT NOT NULL CHECK (would_go_back IN ('definitely', 'yes', 'no'))
)
"""


def connect(path=None):
    """Open the database, creating the file and tables if they don't exist.

    Without a path, uses the DATABASE_PATH setting if there is one, and
    otherwise data/restaurants.db.
    """
    path = Path(path or os.environ.get("DATABASE_PATH") or DEFAULT_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(path)
    # Lets us read columns by name: row["cuisine"] instead of row[2]
    connection.row_factory = sqlite3.Row
    # SQLite doesn't enforce links between tables unless we ask it to
    connection.execute("PRAGMA foreign_keys = ON")

    connection.execute(CREATE_RESTAURANTS)
    connection.execute(CREATE_VISITS)
    return connection
