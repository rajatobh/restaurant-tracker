"""Save and read restaurants: the facts about each place."""


def add_restaurant(db, name, cuisine=None, type=None, price=None, city=None):
    """Save a restaurant and return its id."""
    # "with db" saves the change if it works and undoes it if it fails
    with db:
        cursor = db.execute(
            """
            INSERT INTO restaurants (name, cuisine, type, price, city)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, cuisine, type, price, city),
        )
    return cursor.lastrowid


def get_restaurant(db, restaurant_id):
    """Return one restaurant, or None if the id doesn't exist."""
    return db.execute(
        "SELECT * FROM restaurants WHERE id = ?", (restaurant_id,)
    ).fetchone()


def list_restaurants(db):
    """Return every restaurant, A to Z, ignoring upper and lower case."""
    return db.execute(
        "SELECT * FROM restaurants ORDER BY name COLLATE NOCASE, id"
    ).fetchall()
