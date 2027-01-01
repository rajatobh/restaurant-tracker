import pytest

from restaurant_tracker.formatting import describe_restaurant, escape_markdown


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
