import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL)


def parse_edit(text: str):
    """Find the JSON edit in the AI's reply. Returns None if there is no valid edit."""
    for chunk in _FENCE.findall(text) or [text]:
        start, end = chunk.find("{"), chunk.rfind("}")
        if start == -1 or end < start:
            continue
        try:
            data = json.loads(chunk[start:end + 1])
        except ValueError:
            continue
        if isinstance(data, dict) and all(isinstance(data.get(key), str) for key in ("file", "find", "replace")):
            edit = {"file": data["file"], "find": data["find"], "replace": data["replace"]}
            if isinstance(data.get("note"), str) and data["note"].strip():
                edit["note"] = data["note"].strip()
            return edit
    return None


def check_edit(edit, root: Path = REPO_ROOT):
    """Confirm the file is inside the project and the text to find appears exactly once."""
    base = root.resolve()
    path = (base / edit["file"]).resolve()
    if base not in path.parents or not path.is_file():
        return False, f"Check failed: file not found in the project: {edit['file']}"
    if not edit["find"]:
        return False, "Check failed: the text to find is empty."
    count = path.read_text(encoding="utf-8").count(edit["find"])
    if count != 1:
        return False, f"Check failed: the text to find appears {count} times in {edit['file']}. It must appear exactly once."
    return True, f"Check passed: the text to find appears once in {edit['file']}."


def format_edit(edit: dict) -> str:
    return "\n".join([f"File: {edit['file']}", "", "Existing text:", edit["find"], "", "New text:", edit["replace"]])
