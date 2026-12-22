"""Jira Cloud connection. Uses real Jira when the JIRA_* settings are present,
and simulated keys (SIM-1, SIM-2, ...) when they are not."""
import base64
import json
import os
import re
import urllib.error
import urllib.request
from itertools import count


class JiraError(Exception):
    pass


_sim_numbers = count(1)


def _config():
    return (
        os.environ.get("JIRA_SITE", "").rstrip("/"),
        os.environ.get("JIRA_EMAIL", ""),
        os.environ.get("JIRA_API_TOKEN", ""),
        os.environ.get("JIRA_PROJECT_KEY", "DT"),
    )


def is_configured() -> bool:
    site, email, token, _ = _config()
    return bool(site and email and token)


def browse_url(key: str) -> str:
    """Web address of a Jira item, for the reader to click. Empty when Jira is not connected."""
    site = _config()[0]
    return f"{site}/browse/{key}" if is_configured() else ""


def _request(method: str, path: str, body=None):
    site, email, token, _ = _config()
    data = json.dumps(body).encode("utf-8") if body is not None else None
    auth = base64.b64encode(f"{email}:{token}".encode("utf-8")).decode("ascii")
    request = urllib.request.Request(
        site + path,
        data=data,
        method=method,
        headers={
            "Authorization": f"Basic {auth}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        raise JiraError(f"Jira returned {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise JiraError(f"Could not reach Jira: {exc.reason}") from exc


def check_connection() -> dict:
    if not is_configured():
        return {"configured": False, "message": "Set JIRA_SITE, JIRA_EMAIL, and JIRA_API_TOKEN to connect."}
    me = _request("GET", "/rest/api/3/myself")
    return {"configured": True, "user": me.get("displayName"), "project": _config()[3]}


def _adf(text: str) -> dict:
    """Jira's rich-text format: one paragraph per line of text."""
    lines = [line for line in text.splitlines() if line.strip()] or [" "]
    return {
        "type": "doc",
        "version": 1,
        "content": [
            {"type": "paragraph", "content": [{"type": "text", "text": line[:900]}]}
            for line in lines
        ],
    }


def _create_issue(issue_type: str, summary: str, description: str, parent_key=None) -> str:
    if not is_configured():
        return f"SIM-{next(_sim_numbers)}"
    _, _, _, project = _config()
    fields = {
        "project": {"key": project},
        "issuetype": {"name": issue_type},
        "summary": summary[:250],
        "description": _adf(description),
    }
    if parent_key and not parent_key.startswith("SIM-"):
        fields["parent"] = {"key": parent_key}
    return _request("POST", "/rest/api/3/issue", {"fields": fields})["key"]


def create_epic(summary: str, description: str) -> str:
    return _create_issue("Epic", summary, description)


def create_story(summary: str, description: str, epic_key=None) -> str:
    return _create_issue("Story", summary, description, epic_key)


def title_from(text: str) -> str:
    """The first non-empty line, with markdown symbols removed."""
    for line in text.splitlines():
        clean = re.sub(r"[#*`>\-]+", " ", line).strip()
        if clean:
            return clean[:120]
    return "Untitled"


def split_stories(draft: str) -> list:
    """Split a stories draft into one block per story. Each story starts at its 'Story N:' line when the draft has them."""
    lines = draft.splitlines()
    heads = [i for i, line in enumerate(lines) if re.match(r"^\s*[*#]*\s*story\s*\d+\s*:", line, re.IGNORECASE)]
    if heads:
        ends = heads[1:] + [len(lines)]
        blocks = ["\n".join(lines[start:end]).strip() for start, end in zip(heads, ends)]
        return [block for block in blocks if block] or [draft]
    stories, current = [], []
    for line in draft.splitlines():
        clean = re.sub(r"^[\s\-*\d.)#]+", "", line).replace("*", "").strip()
        if clean.lower().startswith("as a") and current:
            stories.append("\n".join(current))
            current = []
        current.append(line)
    if current:
        stories.append("\n".join(current))
    return [story.strip() for story in stories if story.strip()] or [draft]


def epic_title(text: str) -> str:
    """Title for a Jira epic, with the EPIC: prefix so it is easy to spot on the board."""
    return f"EPIC: {_strip_label(title_from(text))}"


def story_title(text: str) -> str:
    """Title for a Jira story, with the STORY: prefix so it is easy to spot on the board."""
    return f"STORY: {_strip_label(title_from(text))}"


def _strip_label(text: str) -> str:
    """Remove a leading label the AI adds, such as "Title:" or "Epic title:"."""
    return re.sub(r"^\s*(epic title|story title|title|epic|story(?:\s*\d+)?)\s*:\s*", "", text, flags=re.IGNORECASE)
