import pytest

from restaurant_tracker.forms import clean_text, reuse_spelling


@pytest.mark.parametrize(
    "typed, expected", [("  Thai ", "Thai"), ("   ", None), ("", None), (None, None)]
)
def test_clean_text(typed, expected):
    assert clean_text(typed) == expected


@pytest.mark.parametrize(
    "typed, expected",
    [(" thai ", "Thai"), ("Lao", "Lao"), ("Thai food", "Thai food"), (None, None)],
)
def test_reuse_spelling(typed, expected):
    assert reuse_spelling(typed, ["Greek", "Thai"]) == expected
