import json

import pytest

from app import github, runs, stages


def test_replaces_text_only_when_it_appears_once():
    edit = {"file": "a.txt", "find": "old", "replace": "new"}
    assert github.apply_text("the old text", edit) == "the new text"
    with pytest.raises(github.GitHubError):
        github.apply_text("old and old", edit)
    with pytest.raises(github.GitHubError):
        github.apply_text("nothing here", edit)


def test_not_configured_without_a_token():
    assert not github.is_configured()


def test_branch_link_uses_the_repo(monkeypatch):
    monkeypatch.setenv("GITHUB_REPO", "someone/some-repo")
    assert github.branch_url("ai/run-1") == "https://github.com/someone/some-repo/tree/ai/run-1"


def test_approval_without_a_token_says_nothing_was_created(monkeypatch):
    def fake_draft(stage, requirement, previous):
        return json.dumps({
            "file": "app/static/flow.html",
            "find": ".s-pending{background:#FDE68A;opacity:1;color:#1F2937}",
            "replace": ".s-pending{background:#FCD34D;opacity:1;color:#1F2937}",
        })

    monkeypatch.setattr(stages, "draft", fake_draft)
    run = runs.create_run("Change the grey Not started cards to Amber")
    while runs.get_run(run["id"])["current"] < 4:
        runs.advance(run["id"])
        runs.approve(run["id"])
    runs.advance(run["id"])
    approved = runs.approve(run["id"])
    assert "Simulated only: no GitHub token" in approved["history"][4]["output"]
