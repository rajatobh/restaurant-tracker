"""Tidies what was typed into a form before it's saved."""


def clean_text(text):
    """Trim spaces from the ends. Returns None if nothing is left."""
    return (text or "").strip() or None


def reuse_spelling(text, known_values):
    """Tidy text, using a known value's spelling if only upper/lower case differs.

    Typing "thai" when "Thai" is already in use gives "Thai".
    """
    text = clean_text(text)
    for known in known_values:
        if text and text.casefold() == known.casefold():
            return known
    return text
