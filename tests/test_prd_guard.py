import pytest

from app import runs, stages


def test_jira_is_blocked_when_prd_says_already_on_page(monkeypatch):
    replies = {
        "prd": "Status: already on the page\nThe Not started cards are already amber.\n\nProblem: ...",
        "epic": "Title: Amber cards\n\nbody",
    }
    monkeypatch.setattr(stages, "draft", lambda stage, requirement, previous: replies[stage])
    created = []
    monkeypatch.setattr(runs, "_push_to_jira", lambda stage, output, run: created.append(stage) if stage in ("epic", "stories") else "")
    run = runs.create_run("Change the grey Not started cards to Amber")
    runs.advance(run["id"])
    runs.approve(run["id"])
    runs.advance(run["id"])
    with pytest.raises(runs.Conflict):
        runs.approve(run["id"])
    assert created == []


def test_jira_runs_when_prd_says_new_change(monkeypatch):
    replies = {
        "prd": "Status: new change\n\nProblem: ...",
        "epic": "Title: Blue cards\n\nbody",
    }
    monkeypatch.setattr(stages, "draft", lambda stage, requirement, previous: replies[stage])
    created = []
    monkeypatch.setattr(runs, "_push_to_jira", lambda stage, output, run: created.append(stage) if stage in ("epic", "stories") else "")
    run = runs.create_run("Change the grey Not started cards to Blue")
    runs.advance(run["id"])
    runs.approve(run["id"])
    runs.advance(run["id"])
    runs.approve(run["id"])
    assert created == ["epic"]
