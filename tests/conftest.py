import pytest


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    """Keep tests offline: no real AI and no real Jira, even if those settings exist on this PC."""
    for name in ["ANTHROPIC_API_KEY", "JIRA_SITE", "JIRA_EMAIL", "JIRA_API_TOKEN"]:
        monkeypatch.delenv(name, raising=False)
