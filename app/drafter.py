import os

from anthropic import Anthropic

from app.edits import REPO_ROOT

PROMPTS = {
    "prd": "First read the current Flow Page code below. Your reply must start with one line that is exactly 'Status: new change' or 'Status: already on the page'. Use the second only if the change the requirement asks for is already in that code; then add one sentence naming what is there and one sentence suggesting a different small change, such as a new colour. After that line, write a short product requirements doc: problem, users, goals, three requirements, and out of scope. Under 150 words.",
    "epic": "Write a Jira epic: a one-line title, then a three-sentence description. Base it on the PRD.",
    "stories": "Write three Jira user stories from the epic. Start each story with one plain line in the form 'Story N: <short title>'. No bold, no headings, no markdown. Then an 'As a / I want / so that' line and three Given/When/Then test conditions, each on its own line.",
    "dev": "Propose one small change to the Flow Page that delivers the stories above. Keep it to one change. First check the current page code below. If the change the requirement asks for is already on the page, do not repeat it: propose one different small change instead (for example, a new colour), and explain that in the note.",
    "pr": "Write a GitHub pull request title and a short summary of why the change matters. First line: the title only. Then a blank line and up to three short sentences on the purpose. Do not describe the code change and do not say anything was tested or verified.",
}


def _user_message(stage, requirement, previous_output):
    message = f"{PROMPTS[stage]}\n\nRequirement: {requirement}\n\nPrevious output: {previous_output[:4000]}"
    if stage == "prd":
        source = (REPO_ROOT / "app" / "static" / "flow.html").read_text(encoding="utf-8")
        message += "\n\nCurrent contents of app/static/flow.html:\n" + source
    if stage == "dev":
        source = (REPO_ROOT / "app" / "static" / "flow.html").read_text(encoding="utf-8")
        message += (
            "\n\nCurrent contents of app/static/flow.html:\n" + source +
            '\n\nReply with only one JSON object in this form: {"file": "app/static/flow.html", '
            '"find": "<text copied exactly from the file>", "replace": "<new text>", '
            '"note": "<one sentence: if the requested change was already on the page, say so and name the different change you made; otherwise leave empty>"}'
        )
    return message


def draft(stage: str, requirement: str, previous_output: str) -> str:
    """Ask Claude for one stage's draft. Without an API key, return a placeholder."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return f"Draft for '{stage}' (placeholder: no ANTHROPIC_API_KEY set)"
    client = Anthropic(api_key=api_key)
    model = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
    message = client.messages.create(
        model=model,
        max_tokens=4000,
        system="You are a product manager's assistant. Be brief and concrete.",
        messages=[
            {
                "role": "user",
                "content": _user_message(stage, requirement, previous_output),
            }
        ],
    )
    # Newer models can send a "thinking" block first. Use the block that holds the written text.
    text_blocks = [block for block in message.content if getattr(block, "type", "") == "text"]
    if not text_blocks:
        raise RuntimeError("The AI reply had no written text. It may have run out of room, so run this step again.")
    return text_blocks[0].text
