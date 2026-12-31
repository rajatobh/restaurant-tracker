"""Shared test setup. pytest loads this file automatically."""

import pytest

from restaurant_tracker.database import connect


@pytest.fixture
def db(tmp_path):
    """A temporary, empty database, so tests never touch real data."""
    connection = connect(tmp_path / "test.db")
    yield connection
    connection.close()
