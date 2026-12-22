import pytest

from app import github, runs, stages


def test_splits_title_from_description():
    title, description = github.parse_pull_request("Title: Amber cards\n\n- one\n- two")
    assert title == "Amber cards"
    assert description == "- one\n- two"


def test_removes_markdown_from_title():
    title, _ = github.parse_pull_request("**Title:** Make cards amber\nbody")
    assert title == "Make cards amber"


def test_no_token_means_simulated_pull_request(monkeypatch):
    monkeypatch.setattr(stages, "draft", lambda stage, requirement, previous: "Title: X\n\nbody")
    run = runs.create_run("Change the grey Not started cards to Amber")
    runs.get_run(run["id"])["current"] = 5  # the pull request step
    runs.advance(run["id"])
    approved = runs.approve(run["id"])
    assert "Simulated only: no GitHub token" in approved["history"][-1]["output"]


def test_no_branch_blocks_the_pull_request(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    monkeypatch.setattr(stages, "draft", lambda stage, requirement, previous: "Title: X\n\nbody")
    run = runs.create_run("Change the grey Not started cards to Amber")
    runs.get_run(run["id"])["current"] = 5
    runs.advance(run["id"])
    with pytest.raises(runs.Conflict):
        runs.approve(run["id"])


def test_description_includes_the_exact_approved_edit():
    run = {
        "id": "abc123",
        "requirement": "Make the cards amber",
        "history": [{"stage": "dev", "edit": {"file": "app/static/flow.html", "find": "OLD", "replace": "NEW"}}],
    }
    body = runs._pr_body(run, "A short summary.")
    assert "File: app/static/flow.html" in body
    assert "Existing text:\nOLD" in body
    assert "New text:\nNEW" in body
    assert "Requirement: Make the cards amber" in body
