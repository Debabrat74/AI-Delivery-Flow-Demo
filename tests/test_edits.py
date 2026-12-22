import json

import pytest

from app import edits, runs, stages


def test_reads_json_inside_a_code_fence():
    text = 'Here it is:\n```json\n{"file": "a.txt", "find": "old", "replace": "new"}\n```'
    assert edits.parse_edit(text) == {"file": "a.txt", "find": "old", "replace": "new"}


def test_returns_none_when_there_is_no_edit():
    assert edits.parse_edit("no json here") is None


def test_passes_when_text_appears_once(tmp_path):
    (tmp_path / "f.txt").write_text("hello world", encoding="utf-8")
    ok, _ = edits.check_edit({"file": "f.txt", "find": "hello", "replace": "hi"}, tmp_path)
    assert ok


def test_fails_when_text_is_missing_or_repeated(tmp_path):
    (tmp_path / "f.txt").write_text("x x", encoding="utf-8")
    assert not edits.check_edit({"file": "f.txt", "find": "zzz", "replace": "y"}, tmp_path)[0]
    assert not edits.check_edit({"file": "f.txt", "find": "x", "replace": "y"}, tmp_path)[0]


def test_refuses_files_outside_the_project(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (tmp_path / "secret.txt").write_text("abc", encoding="utf-8")
    assert not edits.check_edit({"file": "../secret.txt", "find": "abc", "replace": "x"}, project)[0]


def test_failed_check_blocks_approval(monkeypatch):
    def fake_draft(stage, requirement, previous):
        return json.dumps({"file": "app/static/flow.html", "find": "TEXT NOT IN THE FILE", "replace": "x"})

    monkeypatch.setattr(stages, "draft", fake_draft)
    run = runs.create_run("Change the grey Not started cards to Amber")
    while runs.get_run(run["id"])["current"] < 4:  # the dev step is index 4
        runs.advance(run["id"])
        runs.approve(run["id"])
    runs.advance(run["id"])
    with pytest.raises(runs.Conflict):
        runs.approve(run["id"])


def test_note_is_kept_when_given():
    from app import edits
    reply = '{"file": "app/static/flow.html", "find": "a", "replace": "b", "note": "Already amber; chose blue."}'
    assert edits.parse_edit(reply)["note"] == "Already amber; chose blue."


def test_empty_note_is_ignored():
    from app import edits
    reply = '{"file": "app/static/flow.html", "find": "a", "replace": "b", "note": ""}'
    assert "note" not in edits.parse_edit(reply)
