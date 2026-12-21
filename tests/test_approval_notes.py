from app import runs


def _run_to(run_id, current):
    while runs.get_run(run_id)["current"] < current:
        runs.advance(run_id)
        runs.approve(run_id)


def test_tool_step_says_it_is_simulated():
    run = runs.create_run("Change the grey Not started cards to Amber")
    _run_to(run["id"], 6)  # the test step is index 6
    runs.advance(run["id"])
    runs.approve(run["id"])
    assert "Simulated only" in runs.get_run(run["id"])["history"][6]["output"]


def test_human_step_records_who_approved():
    run = runs.create_run("Change the grey Not started cards to Amber")
    _run_to(run["id"], 7)  # the merge step is index 7, a person's step
    runs.advance(run["id"])
    runs.approve(run["id"])
    assert "Approved by a person" in runs.get_run(run["id"])["history"][7]["output"]
