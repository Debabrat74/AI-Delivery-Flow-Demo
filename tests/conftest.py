import pytest


@pytest.fixture(autouse=True)
def no_api_key(monkeypatch):
    """Keep tests offline: never call the real AI during tests."""
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
