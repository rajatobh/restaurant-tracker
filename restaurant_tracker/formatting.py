"""Turns saved values into text that's ready to show on a page."""

import re


def escape_markdown(text):
    """Make text show exactly as typed, e.g. so "$5 or $6" isn't read as math."""
    return re.sub(r"([\\`*_{}\[\]()<>#+\-.!|~$:])", r"\\\1", text)


def describe_restaurant(row):
    """Sum up a restaurant on one line, e.g. "Thai · cafe · $$ · Davis"."""
    price = "$" * row["price"] if row["price"] else None
    parts = [row["cuisine"], row["type"], price, row["city"]]
    return " · ".join(part for part in parts if part)
