import pytest
from fastapi.testclient import TestClient

from expense_app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A test client backed by a brand-new SQLite file for each test."""
    monkeypatch.setenv("EXPENSE_DB_PATH", str(tmp_path / "test_expenses.db"))
    with TestClient(app) as c:
        yield c
