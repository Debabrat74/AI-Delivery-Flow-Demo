from app import jira


def test_epic_title_gets_epic_prefix():
    assert jira.epic_title("## **Reorder reminder**\nmore text") == "EPIC: Reorder reminder"


def test_story_title_gets_story_prefix():
    assert jira.story_title("## **Amber for cards**\nmore text") == "STORY: Amber for cards"


def test_label_from_draft_is_removed():
    assert jira.epic_title("**Title:** Change the card color") == "EPIC: Change the card color"
    assert jira.story_title("**Story title:** Amber cards") == "STORY: Amber cards"
