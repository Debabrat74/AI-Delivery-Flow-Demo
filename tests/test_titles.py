from app import jira


def test_epic_title_gets_epic_prefix():
    assert jira.epic_title("## **Reorder reminder**\nmore text") == "EPIC: Reorder reminder"


def test_story_title_gets_story_prefix():
    assert jira.story_title("## **Amber for cards**\nmore text") == "STORY: Amber for cards"
