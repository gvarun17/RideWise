from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from api.config import get_settings
from api.main import app


@pytest.fixture(autouse=True)
def clean_settings(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # Run in an empty folder so a local .env file is not picked up.
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    get_settings.cache_clear()


def test_startup_fails_without_database_url() -> None:
    with pytest.raises(ValidationError, match="DATABASE_URL"), TestClient(app):
        pass


def test_startup_works_with_database_url_and_empty_api_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://u:p@localhost:5432/db")
    with TestClient(app) as client:
        assert client.get("/healthz").status_code == 200
    assert get_settings().ANTHROPIC_API_KEY == ""
