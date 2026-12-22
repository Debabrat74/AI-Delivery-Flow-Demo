"""GitHub connection. Creates a branch and commit for an approved dev change when GITHUB_TOKEN is set."""
import base64
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request


class GitHubError(Exception):
    pass


def _config():
    return (
        os.environ.get("GITHUB_TOKEN", ""),
        os.environ.get("GITHUB_REPO", "Debabrat74/AI-Delivery-Flow-Demo"),
    )


def is_configured() -> bool:
    return bool(_config()[0])


def branch_url(branch: str) -> str:
    return f"https://github.com/{_config()[1]}/tree/{branch}"


def _request(method: str, path: str, body=None):
    token, repo = _config()
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}{path}",
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "ai-delivery-flow-demo",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        raise GitHubError(f"GitHub returned {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise GitHubError(f"Could not reach GitHub: {exc.reason}") from exc


def check_connection() -> dict:
    if not is_configured():
        return {"configured": False, "message": "Set GITHUB_TOKEN in your .env file to connect."}
    info = _request("GET", "")
    return {"configured": True, "repo": info.get("full_name"), "default_branch": info.get("default_branch")}


def apply_text(content: str, edit: dict) -> str:
    """Replace the text, but only if it appears exactly once. Otherwise change nothing."""
    count = content.count(edit["find"])
    if count != 1:
        raise GitHubError(f"The text to find appears {count} times in {edit['file']} on GitHub. Nothing was changed.")
    return content.replace(edit["find"], edit["replace"], 1)


def create_dev_branch(run_id: str, edit: dict) -> dict:
    """Create a branch from the default branch and commit the edit to it."""
    base = _request("GET", "").get("default_branch", "main")
    base_sha = _request("GET", f"/git/ref/heads/{base}")["object"]["sha"]
    current = _request("GET", f"/contents/{edit['file']}?ref={base}")
    content = base64.b64decode(current["content"]).decode("utf-8")
    new_content = apply_text(content, edit)
    branch = f"ai/run-{run_id}"
    _request("POST", "/git/refs", {"ref": f"refs/heads/{branch}", "sha": base_sha})
    result = _request("PUT", f"/contents/{edit['file']}", {
        "message": f"AI dev change for run {run_id}",
        "content": base64.b64encode(new_content.encode("utf-8")).decode("ascii"),
        "sha": current["sha"],
        "branch": branch,
    })
    return {"branch": branch, "commit_url": result["commit"]["html_url"]}


def parse_pull_request(text: str):
    """Split the AI's reply into a title (first line) and a description (the rest)."""
    lines = [line for line in text.strip().splitlines() if line.strip()]
    first = re.sub(r"[*#`]", "", lines[0]).strip() if lines else ""
    title = re.sub(r"^(pull request )?title\s*:\s*", "", first, flags=re.IGNORECASE).strip()
    description = "\n".join(lines[1:]).strip()
    return (title or "AI pull request")[:250], description


def open_pull_request(branch: str, title: str, body: str) -> dict:
    """Open a pull request from the branch into the default branch. Reuse one that is already open."""
    owner = _config()[1].split("/")[0]
    query = urllib.parse.quote(f"{owner}:{branch}", safe="")
    existing = _request("GET", f"/pulls?state=open&head={query}")
    if existing:
        return {"number": existing[0]["number"], "url": existing[0]["html_url"]}
    base = _request("GET", "").get("default_branch", "main")
    pr = _request("POST", "/pulls", {"title": title, "head": branch, "base": base, "body": body})
    return {"number": pr["number"], "url": pr["html_url"]}


def latest_test_run(branch: str, sha: str = None, label: str = "Tests", workflow: str = None) -> dict:
    """Read the newest GitHub Actions run for a branch (or only for one commit, if sha is given): running, passed, failed, or none yet."""
    query = urllib.parse.quote(branch, safe="")
    if workflow:
        path = f"/actions/workflows/{workflow}/runs?branch={query}&per_page=10"
    else:
        path = f"/actions/runs?branch={query}&per_page=10"
    found = _request("GET", path).get("workflow_runs", [])
    if sha:
        found = [r for r in found if r.get("head_sha") == sha]
    if not found:
        return {"state": "none", "message": f"No {label} run found yet for {branch}. GitHub may still be starting it. Run this step again in a minute."}
    latest = found[0]
    url = latest["html_url"]
    if latest["status"] != "completed":
        return {"state": "running", "message": f"{label} run is still going ({latest['status']}). Run this step again in a minute.\n{label} run: {url}"}
    if latest.get("conclusion") == "success":
        return {"state": "passed", "message": f"{label} passed on GitHub.\n{label} run: {url}"}
    return {"state": "failed", "message": f"{label} failed on GitHub ({latest.get('conclusion')}). Fix the change before approving.\n{label} run: {url}"}


def merge_pull_request(number: int) -> dict:
    """Merge the pull request into the default branch (squash). GitHub refuses if it is not mergeable."""
    result = _request("PUT", f"/pulls/{number}/merge", {"merge_method": "squash"})
    if not result.get("merged"):
        raise GitHubError(f"GitHub did not merge pull request #{number}: {result.get('message', 'unknown reason')}")
    return {"sha": result.get("sha", "")}


def find_open_pull_request(branch: str):
    """The number of the open pull request from this branch, or None if there isn't one."""
    owner = _config()[1].split("/")[0]
    query = urllib.parse.quote(f"{owner}:{branch}", safe="")
    existing = _request("GET", f"/pulls?state=open&head={query}")
    return existing[0]["number"] if existing else None


def merged_commit_sha(number: int) -> str:
    """The commit that a merged pull request created on main, or '' if it has none."""
    pr = _request("GET", f"/pulls/{number}")
    return pr.get("merge_commit_sha") or ""
