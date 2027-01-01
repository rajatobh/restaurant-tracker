import pytest

from restaurant_tracker.formatting import (
    describe_restaurant,
    escape_markdown,
    label_restaurants,
)


@pytest.mark.parametrize(
    "restaurant, expected",
    [
        (
            {"cuisine": "Thai", "type": "cafe", "price": 2, "city": "Davis"},
            "Thai · cafe · $$ · Davis",
        ),
        ({"cuisine": "Thai", "type": None, "price": None, "city": None}, "Thai"),
        ({"cuisine": None, "type": None, "price": None, "city": None}, ""),
    ],
)
def test_describe_restaurant_skips_missing_details(restaurant, expected):
    assert describe_restaurant(restaurant) == expected


def test_escape_markdown():
    assert escape_markdown("$5 *deal*") == r"\$5 \*deal\*"
    assert escape_markdown("Plain name") == "Plain name"


def test_label_restaurants_makes_identical_places_different():
    def place(id, name, city=None):
        return {
            "id": id, "name": name, "cuisine": None, "type": None, "price": None,
            "city": city,
        }

    places = [place(1, "Cafe", "Davis"), place(2, "Cafe"), place(3, "Cafe")]
    assert label_restaurants(places) == {1: "Cafe (Davis)", 2: "Cafe #2", 3: "Cafe #3"}
