from app.drafter import draft


def test_placeholder_when_no_key():
    text = draft("prd", "Add a milk reminder", "")
    assert "placeholder" in text
