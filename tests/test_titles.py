from app import jira


def test_epic_title_gets_epic_prefix():
    assert jira.epic_title("## **Reorder reminder**\nmore text") == "EPIC: Reorder reminder"


def test_story_title_gets_story_prefix():
    assert jira.story_title("## **Amber for cards**\nmore text") == "STORY: Amber for cards"


def test_label_from_draft_is_removed():
    assert jira.epic_title("**Title:** Change the card color") == "EPIC: Change the card color"
    assert jira.story_title("**Story title:** Amber cards") == "STORY: Amber cards"


def test_story_titles_come_from_numbered_headings():
    from app import jira
    draft = (
        "Story 1: Grey background for Not started cards\n"
        "As a user, I want grey, so that steps recede.\n"
        "- Given a step is Not started, When it renders, Then it is grey.\n\n"
        "Story 2: Waiting cards stay orange\n"
        "As a user, I want orange kept, so that action stands out.\n"
        "- Given a Waiting card, When it renders, Then it is orange.\n"
    )
    titles = [jira.story_title(story) for story in jira.split_stories(draft)]
    assert titles == [
        "STORY: Grey background for Not started cards",
        "STORY: Waiting cards stay orange",
    ]


def test_bold_numbered_headings_also_work():
    from app import jira
    draft = "**Story 1: Grey cards**\n**As a** user,\n**Story 2: Orange cards**\n**As a** owner,\n"
    titles = [jira.story_title(story) for story in jira.split_stories(draft)]
    assert titles == ["STORY: Grey cards", "STORY: Orange cards"]
