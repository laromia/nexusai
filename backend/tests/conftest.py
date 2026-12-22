
import pytest

from app.db import usage as usage_db


@pytest.fixture(autouse=True)
def isolate_usage_database(tmp_path, monkeypatch):
    monkeypatch.setattr(usage_db, "DB_PATH", tmp_path / "usage.db")
