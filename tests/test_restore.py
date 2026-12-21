from app import runs


def test_run_comes_back_after_a_restart():
    run = runs.create_run("Change the grey Not started cards to Amber")
    run_id = run["id"]
    runs.advance(run_id)  # the PRD step is now waiting for approval
    runs._RUNS.pop(run_id)  # simulate a restart: the server forgets the run
    assert runs.restore_runs() >= 1
    restored = runs.get_run(run_id)
    assert restored["status"] == "waiting_approval"
    assert restored["requirement"] == "Change the grey Not started cards to Amber"
