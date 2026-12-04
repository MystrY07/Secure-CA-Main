import pytest
import database

from app import app
from database import init_db


@pytest.fixture
def client(tmp_path, monkeypatch):  # monkeypatch for temp override of db config
    # temp database for testing
    monkeypatch.setattr(
        database,
        "DB_NAME",
        tmp_path / "todo_test.db"
    )

    monkeypatch.setitem(app.config, "TESTING", True)

    init_db()

    with app.test_client() as client:
        yield client
