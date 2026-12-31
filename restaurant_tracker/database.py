"""Opens the SQLite database and creates its tables."""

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


def connect(path=DEFAULT_PATH):
    """Open the database, creating the file and tables if they don't exist."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(path)
    # Lets us read columns by name: row["cuisine"] instead of row[2]
    connection.row_factory = sqlite3.Row
    # SQLite doesn't enforce links between tables unless we ask it to
    connection.execute("PRAGMA foreign_keys = ON")

    connection.execute(CREATE_RESTAURANTS)
    return connection
