import uuid
from datetime import datetime

from app import edits, github, jira, records
from app.stages import STAGES, run_stage


class NotFound(Exception):
    pass


class Conflict(Exception):
    pass


_RUNS: dict[str, dict] = {}


def create_run(requirement: str) -> dict:
    """Start a run. The requirement stage is the input, so it is approved right away."""
    run_id = uuid.uuid4().hex[:8]
    run = {
        "id": run_id,
        "requirement": requirement,
        "current": 1,
        "status": "ready",
        "jira_epic": None,
        "history": [
            {"stage": STAGES[0][0], "kind": STAGES[0][1], "output": requirement, "approved": True}
        ],
    }
    _RUNS[run_id] = run
    records.write_record(run)
    return run


def get_run(run_id: str) -> dict:
    run = _RUNS.get(run_id)
    if run is None:
        raise NotFound(run_id)
    return run


def _check_dev_edit(entry: dict) -> None:
    """Check the AI's proposed file edit before anyone can approve it."""
    edit = edits.parse_edit(entry["output"])
    if edit is None:
        entry["edit_ok"] = False
        entry["output"] += "\n\nCheck failed: the reply did not contain a usable edit. Run this step again."
        return
    ok, message = edits.check_edit(edit)
    entry["edit"] = edit
    entry["edit_ok"] = ok
    text = edits.format_edit(edit) + "\n\n" + message
    if edit.get("note"):
        text = f"Note: {edit['note']}\n\n" + text
    entry["output"] = text


def _check_workflow(run: dict, stage: str, label: str, branch: str, sha: str = None, workflow: str = None) -> dict:
    """Read a GitHub Actions result. Only a passed result can move on."""
    result = github.latest_test_run(branch, sha, label, workflow=workflow)
    entry = {"stage": stage, "kind": "tool", "output": result["message"], "approved": False, "test_state": result["state"]}
    last = run["history"][-1]
    if last["stage"] == stage and not last["approved"]:
        run["history"][-1] = entry
    else:
        run["history"].append(entry)
    run["status"] = "waiting_approval" if result["state"] == "passed" else "ready"
    records.write_record(run)
    return run


def _check_tests(run: dict) -> dict:
    """Read the GitHub test result for this run's branch."""
    if not run.get("branch"):
        raise Conflict("No branch exists for this run yet, so there are no tests to check. Run the Dev step first.")
    return _check_workflow(run, "test", "Tests", run["branch"], workflow="ci.yml")


def _check_ci(run: dict) -> dict:
    """Read the GitHub CI result for the exact commit the merge created on main."""
    if not run.get("merge_sha") and run.get("pull_request_number") and github.is_configured():
        # Runs merged before the merge commit was saved: ask GitHub for it.
        run["merge_sha"] = github.merged_commit_sha(run["pull_request_number"])
    if not run.get("merge_sha"):
        raise Conflict("The merge has not happened yet, so there is no commit on main to check. Run the Merge step first.")
    return _check_workflow(run, "ci", "CI", "main", run["merge_sha"], workflow="ci.yml")


def _check_cd(run: dict) -> dict:
    """Read the GitHub Deploy result for the exact commit the merge created on main."""
    if not run.get("merge_sha"):
        raise Conflict("The merge has not happened yet, so there is nothing to deploy. Run the Merge step first.")
    return _check_workflow(run, "cd", "Deploy", "main", run["merge_sha"], workflow="deploy.yml")


def advance(run_id: str) -> dict:
    run = get_run(run_id)
    if run["status"] == "done":
        raise Conflict("This run is already done.")
    if run["status"] != "ready":
        raise Conflict("Approve the current step before moving on.")
    name, kind = STAGES[run["current"]]
    if name == "test" and github.is_configured():
        return _check_tests(run)
    if name == "ci" and github.is_configured():
        return _check_ci(run)
    if name == "cd" and github.is_configured():
        return _check_cd(run)
    previous = run["history"][-1]["output"]
    output = run_stage(name, kind, run["requirement"], previous)
    entry = {"stage": name, "kind": kind, "output": output, "approved": False}
    if name == "dev" and "no ANTHROPIC_API_KEY set" not in output:
        _check_dev_edit(entry)
    run["history"].append(entry)
    run["status"] = "waiting_approval"
    records.write_record(run)
    return run


def _created_note(label: str, items: list) -> str:
    """Text shown in the panel: what was created, its Jira title, and a clickable address when Jira is connected."""
    keys = [key for key, _ in items]
    if not jira.is_configured():
        return f"{label}: {', '.join(keys)} (simulated, Jira not connected)"
    lines = [f"{label}: {', '.join(keys)}"]
    for key, title in items:
        lines.append(f"Jira title: {title}")
        lines.append(f"Open in Jira: {jira.browse_url(key)}")
    return "\n".join(lines)


def _push_to_jira(stage: str, output: str, run: dict) -> str:
    """Create the Jira items for an approved step. Raises JiraError if Jira refuses."""
    if stage == "epic":
        title = jira.epic_title(output)
        key = jira.create_epic(title, output)
        run["jira_epic"] = key
        return _created_note("Jira epic created", [(key, title)])
    if stage == "stories":
        items = []
        for story in jira.split_stories(output):
            title = jira.story_title(story)
            items.append((jira.create_story(title, story, run.get("jira_epic")), title))
        run["jira_stories"] = [key for key, _ in items]
        return _created_note("Jira stories created", items)
    return ""


def _apply_dev_edit(run: dict, edit: dict) -> str:
    """Create the branch and commit on GitHub, or say plainly that nothing was created."""
    if not github.is_configured():
        return "Simulated only: no GitHub token is set, so nothing was created on GitHub."
    result = github.create_dev_branch(run["id"], edit)
    run["branch"] = result["branch"]
    return (f"Branch created on GitHub: {result['branch']}\n"
            f"Open branch: {github.branch_url(result['branch'])}\n"
            f"Commit: {result['commit_url']}")


def _pr_body(run: dict, description: str) -> str:
    """The pull request description: the AI's text, then the links back to the requirement and Jira."""
    lines = [description, ""]
    edit = next((step["edit"] for step in run["history"] if step.get("stage") == "dev" and step.get("edit")), None)
    if edit:
        lines += ["What changed (from the approved edit):", edits.format_edit(edit), ""]
    lines.append(f"Requirement: {run['requirement']}")
    if run.get("jira_epic"):
        lines.append(f"Jira epic: {run['jira_epic']} {jira.browse_url(run['jira_epic'])}".rstrip())
    for key in run.get("jira_stories", []):
        lines.append(f"Jira story: {key} {jira.browse_url(key)}".rstrip())
    lines += ["", f"Created by the AI Delivery Flow demo, run {run['id']}."]
    return "\n".join(lines)


def _open_pull_request(run: dict, text: str) -> str:
    """Open the pull request on GitHub, or say plainly that nothing was created."""
    if not github.is_configured():
        return "Simulated only: no GitHub token is set, so no pull request was opened."
    if not run.get("branch"):
        raise Conflict("No branch exists for this run yet, so there is no pull request to open. Run the Dev step first.")
    title, description = github.parse_pull_request(text)
    pr = github.open_pull_request(run["branch"], title, _pr_body(run, description))
    run["pull_request"] = pr["url"]
    run["pull_request_number"] = pr["number"]
    return f"Pull request #{pr['number']} opened: {title}\nOpen pull request: {pr['url']}"


def _merge_pull_request(run: dict) -> str:
    """Merge the pull request into main on GitHub, or say plainly that nothing was merged."""
    if not github.is_configured():
        return "Simulated only: no GitHub token is set, so nothing was merged."
    number = run.get("pull_request_number")
    if not number and run.get("branch"):
        number = github.find_open_pull_request(run["branch"])
    if not number:
        raise Conflict("No pull request is open for this run, so there is nothing to merge. Run the pull request step first.")
    run["pull_request_number"] = number
    result = github.merge_pull_request(number)
    run["merge_sha"] = result["sha"]
    return f"Merged pull request #{number} into main.\nMerge commit: {result['sha']}"


def _already_on_page(run: dict) -> bool:
    """True if the most recent PRD said the requested change is already on the page."""
    for entry in reversed(run["history"]):
        if entry["stage"] == "prd":
            return entry["output"].lstrip().lower().startswith("status: already on the page")
    return False


def approve(run_id: str) -> dict:
    run = get_run(run_id)
    if run["status"] != "waiting_approval":
        raise Conflict("Nothing is waiting for approval.")
    entry = run["history"][-1]
    if entry.get("edit_ok") is False:
        raise Conflict("This proposed edit did not pass its check, so it can't be approved. Run this step again.")
    if entry["stage"] in ("epic", "stories") and _already_on_page(run):
        raise Conflict("The PRD says this change is already on the page, so no Jira items were created. Start a new run with a different requirement.")
    # Jira runs first. If it fails, the step stays waiting, so nothing is approved
    # that didn't reach Jira. (If a later story fails after earlier ones were created,
    # the earlier ones remain in Jira. That's a known limit of this demo.)
    if entry["stage"] == "dev" and entry.get("edit"):
        note = _apply_dev_edit(run, entry["edit"])
    elif entry["stage"] == "pr":
        note = _open_pull_request(run, entry["output"])
    elif entry["stage"] == "merge":
        note = _merge_pull_request(run)
    else:
        note = _push_to_jira(entry["stage"], entry["output"], run)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    if entry["kind"] == "human":
        approval = f"Approved by a person on {stamp}."
        note = f"{note}\n\n{approval}" if note else approval
    elif not note and entry["kind"] == "tool":
        if entry.get("test_state"):
            note = f"Approved on {stamp}. Checked on GitHub."
        else:
            note = f"Approved on {stamp}. Simulated only: nothing was created in a real system yet."
    if note:
        entry["output"] += "\n\n" + note
    entry["approved"] = True
    run["current"] += 1
    run["status"] = "done" if run["current"] >= len(STAGES) else "ready"
    records.write_record(run)
    return run


def restore_runs() -> int:
    """Put back runs saved before a restart. Returns how many were restored."""
    restored = 0
    for saved in records.load_records():
        run_id = saved.get("id")
        if run_id and run_id not in _RUNS:
            _RUNS[run_id] = saved
            restored += 1
    return restored
