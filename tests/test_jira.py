from fastapi.testclient import TestClient

from app import jira, runs
from app.jira import JiraError
from app.main import app

client = TestClient(app)


def test_split_stories_finds_each_as_a_block():
    draft = (
        "1. As a shopper, I want a reminder, so that I never run out.\n"
        "   - Given milk is low, when the day arrives, then a text is sent\n"
        "2. As a shopper, I want to snooze it, so that I can wait.\n"
        "   - Given I tap snooze, then the reminder waits a week"
    )
    assert len(jira.split_stories(draft)) == 2


def test_title_removes_markdown():
    assert jira.title_from("## **Reorder reminder**\nmore text") == "Reorder reminder"


def test_approving_epic_records_a_simulated_key():
    run_id = runs.create_run("Add a reorder reminder for milk")["id"]
    runs.advance(run_id)
    runs.approve(run_id)
    runs.advance(run_id)
    result = runs.approve(run_id)
    assert "Jira epic created: SIM-" in result["history"][2]["output"]
    assert result["jira_epic"].startswith("SIM-")


def test_failed_jira_keeps_the_step_waiting(monkeypatch):
    run_id = runs.create_run("Add a reorder reminder for milk")["id"]
    runs.advance(run_id)
    runs.approve(run_id)
    runs.advance(run_id)

    def jira_is_down(summary, description, epic_key=None):
        raise JiraError("Jira is down")

    monkeypatch.setattr(jira, "create_epic", jira_is_down)
    response = client.post(f"/runs/{run_id}/approve")
    assert response.status_code == 502
    assert runs.get_run(run_id)["status"] == "waiting_approval"


def test_jira_status_reports_not_configured():
    data = client.get("/jira/status").json()
    assert data["configured"] is False
