from app import jira, runs


def test_browse_link_when_jira_is_connected(monkeypatch):
    monkeypatch.setenv("JIRA_SITE", "https://example.atlassian.net")
    monkeypatch.setenv("JIRA_EMAIL", "someone@example.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "test-token")
    assert jira.browse_url("DT-7") == "https://example.atlassian.net/browse/DT-7"


def test_no_link_when_jira_is_not_connected():
    assert jira.browse_url("SIM-1") == ""


def test_simulated_note_says_it_is_not_real():
    assert "simulated" in runs._created_note("Jira epic created", [("SIM-1", "EPIC: Test")])
