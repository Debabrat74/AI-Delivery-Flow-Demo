import pytest

from app import github, runs, stages


def test_no_token_means_simulated_merge(monkeypatch):
    monkeypatch.setattr(stages, "draft", lambda stage, requirement, previous: "Title: X\n\nbody")
    run = runs.create_run("Change the grey Not started cards to Amber")
    runs.get_run(run["id"])["current"] = 7  # the merge step is a person's step
    runs.advance(run["id"])
    approved = runs.approve(run["id"])
    assert "Simulated only: no GitHub token" in approved["history"][-1]["output"]


def test_merge_needs_an_open_pull_request(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    run = runs.create_run("Change the grey Not started cards to Amber")
    runs.get_run(run["id"])["current"] = 7
    runs.advance(run["id"])
    with pytest.raises(runs.Conflict):
        runs.approve(run["id"])


def test_ci_needs_a_merge_first(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    run = runs.create_run("Change the grey Not started cards to Amber")
    runs.get_run(run["id"])["current"] = 8  # the CI step
    with pytest.raises(runs.Conflict):
        runs.advance(run["id"])


def test_ci_passes_only_for_the_merge_commit(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    seen = {}

    def fake_check(branch, sha=None, label="Tests", workflow=None):
        seen.update(branch=branch, sha=sha, label=label, workflow=workflow)
        return {"state": "passed", "message": "CI passed on GitHub.\nCI run: https://example.com/run/7"}

    monkeypatch.setattr(github, "latest_test_run", fake_check)
    run = runs.create_run("Change the grey Not started cards to Amber")
    run["merge_sha"] = "abc123"
    runs.get_run(run["id"])["current"] = 8
    runs.advance(run["id"])
    assert seen == {"branch": "main", "sha": "abc123", "label": "CI", "workflow": "ci.yml"}
    approved = runs.approve(run["id"])
    assert "Checked on GitHub." in approved["history"][-1]["output"]
    assert "Simulated only" not in approved["history"][-1]["output"]


def test_ci_reads_the_merge_commit_for_older_runs(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    monkeypatch.setattr(github, "merged_commit_sha", lambda number: "from-github")
    seen = {}

    def fake_check(branch, sha=None, label="Tests", workflow=None):
        seen["sha"] = sha
        return {"state": "running", "message": "CI run is still going."}

    monkeypatch.setattr(github, "latest_test_run", fake_check)
    run = runs.create_run("Change the grey Not started cards to Amber")
    run["pull_request_number"] = 2
    runs.get_run(run["id"])["current"] = 8
    runs.advance(run["id"])
    assert seen["sha"] == "from-github"
    assert run["merge_sha"] == "from-github"


def test_cd_reads_the_deploy_workflow_for_the_merge_commit(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    seen = {}

    def fake_check(branch, sha=None, label="Tests", workflow=None):
        seen.update(branch=branch, sha=sha, label=label, workflow=workflow)
        return {"state": "passed", "message": "Deploy passed on GitHub."}

    monkeypatch.setattr(github, "latest_test_run", fake_check)
    run = runs.create_run("Change the grey Not started cards to Amber")
    run["merge_sha"] = "abc123"
    runs.get_run(run["id"])["current"] = 9
    runs.advance(run["id"])
    assert seen == {"branch": "main", "sha": "abc123", "label": "Deploy", "workflow": "deploy.yml"}
    approved = runs.approve(run["id"])
    assert "Checked on GitHub." in approved["history"][-1]["output"]


def test_cd_needs_a_merge_first(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    run = runs.create_run("Change the grey Not started cards to Amber")
    runs.get_run(run["id"])["current"] = 9
    with pytest.raises(runs.Conflict):
        runs.advance(run["id"])
