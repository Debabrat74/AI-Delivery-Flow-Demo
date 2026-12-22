import pytest


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    """Keep tests offline: no real AI and no real Jira, even if those settings exist on this PC."""
    for name in ["ANTHROPIC_API_KEY", "JIRA_SITE", "JIRA_EMAIL", "JIRA_API_TOKEN", "GITHUB_TOKEN", "GITHUB_REPO"]:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture(autouse=True)
def records_dir(monkeypatch, tmp_path):
    """Write run documents to a temporary folder during tests, never into the real docs folder."""
    from app import records

    monkeypatch.setattr(records, "RECORDS_DIR", tmp_path / "runs")
