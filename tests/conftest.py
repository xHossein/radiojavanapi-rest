import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.security import reset_rate_limits
from app.settings import Settings


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch):
    """Keep tests independent of the developer's .env file."""
    
    monkeypatch.setattr("app.security.get_settings", lambda: Settings(_env_file=None))
    reset_rate_limits()


@pytest.fixture
def client():
    yield TestClient(app, raise_server_exceptions=False)
    reset_rate_limits()


@pytest.fixture
def use_settings(monkeypatch):
    """Apply settings for one test, e.g. use_settings(rate_limit_per_minute=2)."""

    def apply(**overrides):
        monkeypatch.setattr(
            "app.security.get_settings",
            lambda: Settings(_env_file=None, **overrides),
        )

    return apply