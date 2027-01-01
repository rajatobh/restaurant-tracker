"""Save and read visits: what I thought of a restaurant each time I went."""

# Each visit comes back with its restaurant's details alongside it
SELECT_VISITS = """
SELECT
    visits.*,
    restaurants.name,
    restaurants.cuisine,
    restaurants.type,
    restaurants.price,
    restaurants.city
FROM visits
JOIN restaurants ON restaurants.id = visits.restaurant_id
"""


def add_visit(
    db, restaurant_id, visited_on, would_go_back, mood=None, good=None, bad=None
):
    """Save a visit and return its id.

    visited_on is text like "2026-12-01".
    would_go_back is "definitely", "yes" or "no".
    """
    with db:
        cursor = db.execute(
            """
            INSERT INTO visits
                (restaurant_id, visited_on, would_go_back, mood, good, bad)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (restaurant_id, visited_on, would_go_back, mood, good, bad),
        )
    return cursor.lastrowid


def get_visit(db, visit_id):
    """Return one visit, or None if the id doesn't exist."""
    return db.execute(SELECT_VISITS + "WHERE visits.id = ?", (visit_id,)).fetchone()


def list_visits(db):
    """Return every visit, newest first."""
    return db.execute(
        SELECT_VISITS + "ORDER BY visits.visited_on DESC, visits.id DESC"
    ).fetchall()


def update_visit(
    db, visit_id, restaurant_id, visited_on, would_go_back, mood, good, bad
):
    """Replace a visit's details. Returns False if the id doesn't exist.

    Every field is required, so a forgotten one can't be blanked by accident.
    """
    with db:
        cursor = db.execute(
            """
            UPDATE visits
            SET restaurant_id = ?, visited_on = ?, would_go_back = ?,
                mood = ?, good = ?, bad = ?
            WHERE id = ?
            """,
            (restaurant_id, visited_on, would_go_back, mood, good, bad, visit_id),
        )
    return cursor.rowcount == 1


def delete_visit(db, visit_id):
    """Delete a visit but keep its restaurant. Returns False if the id doesn't exist."""
    with db:
        cursor = db.execute("DELETE FROM visits WHERE id = ?", (visit_id,))
    return cursor.rowcount == 1
