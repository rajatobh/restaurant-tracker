"""Turns saved values into text that's ready to show on a page."""

import re
from collections import Counter


def escape_markdown(text):
    """Make text show exactly as typed, e.g. so "$5 or $6" isn't read as math."""
    return re.sub(r"([\\`*_{}\[\]()<>#+\-.!|~$:])", r"\\\1", text)


def describe_restaurant(row):
    """Sum up a restaurant on one line, e.g. "Thai · cafe · $$ · Davis"."""
    price = "$" * row["price"] if row["price"] else None
    parts = [row["cuisine"], row["type"], price, row["city"]]
    return " · ".join(part for part in parts if part)


def label_restaurants(restaurants):
    """Return {id: label} for a dropdown, e.g. {1: "Test Cafe (Thai · Davis)"}.

    Places that would look identical get their id added. Streamlit identifies a
    choice by its label, so two matching labels could pick the wrong place.
    """
    labels = {}
    for restaurant in restaurants:
        details = describe_restaurant(restaurant)
        name = restaurant["name"]
        labels[restaurant["id"]] = f"{name} ({details})" if details else name

    counts = Counter(labels.values())
    return {
        id: f"{label} #{id}" if counts[label] > 1 else label
        for id, label in labels.items()
    }
